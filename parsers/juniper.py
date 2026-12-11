"""Read-only Junos hierarchical and set-style configuration inventory."""
import re
TOKEN = re.compile(r'#[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|[{};\[\]]|[^\s{};\[\]"#]+')
SECRET = re.compile(r'(?i)(?:password|secret|private-key|authentication-key|community|pre-shared-key|encrypted-password|ascii-text|hexadecimal)')
def is_junos(raw):
    return bool(re.search(r'(?m)^\s*(?:version\s+[\w.-]+;|(?:system|security|interfaces|groups)\s*\{|set\s+(?:system|security|interfaces|groups)\s+)', raw)) and not bool(re.search(r'(?m)^\s*config\s+system\s+',raw))
def masked(parts):
    out=[]
    for part in parts:
        words=part.split()
        for i,w in enumerate(words):
            if SECRET.fullmatch(w):
                words=words[:i+1]+(['[redacted]'] if i+1<len(words) else [])
                break
        out.append(" ".join(words))
    return out
def parse(raw):
    rows=[]
    warnings=[]
    stack=[]
    pending=[]
    start=1
    line=1
    last=0
    if re.search(r'(?m)^\s*set\s+',raw) and not re.search(r'(?m)^\s*(?:system|security|interfaces|groups)\s*\{',raw):
        for n,s in enumerate(raw.splitlines(),1):
            s=s.strip()
            if s.startswith(("set ","deactivate ","activate ")):
                cmd,_,rest=s.partition(" ")
                rows.append({"Section":rest.split()[0] if rest.split() else "", "Path":" / ".join(masked([rest])), "Statement":cmd,"Line":n,"State":"Directive"})
        return rows,warnings
    for m in TOKEN.finditer(raw):
        line+=raw.count("\n",last,m.start())
        t=m.group()
        last=m.end()
        here=line
        line+=t.count("\n")
        if t.startswith(("#","/*")):
            continue
        if t=="{":
            if len(stack)>=128:
                raise ValueError("Configuration nesting limit exceeded")
            stack.append(" ".join(pending))
            pending=[]
        elif t==";":
            if pending:
                parts=stack+[" ".join(pending)]
                safe=masked(parts)
                rows.append({"Section":safe[0].removeprefix("inactive: ").split()[0],"Path":" / ".join(safe[:-1]),"Statement":safe[-1],"Line":start,"State":"Inactive" if any(p.startswith("inactive:") for p in parts) else "Configured"})
            pending=[]
        elif t=="}":
            if pending:
                warnings.append(f"Unterminated statement near line {here}")
                pending=[]
            if stack:
                stack.pop()
            else:
                warnings.append(f"Unexpected closing brace at line {here}")
        else:
            if not pending:
                start=here
            pending.append(t)
        if len(rows)>200000:
            raise ValueError("Configuration statement limit exceeded")
    if stack or pending:
        warnings.append("Incomplete configuration structure")
    return rows,warnings
