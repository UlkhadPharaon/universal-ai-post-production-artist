"""Test the installed Hermes prompt loader with an isolated copy, never edit live settings."""
from pathlib import Path
import hashlib
import tempfile

from orchestrator import PROFILE, DEFAULT
from workflow import save

BOOTSTRAP = '''## Capability coordination
For substantial specialized or multi-step work, decide whether discovery or cross-skill coordination is needed before execution. When needed, load `capability-orchestrator` through `skill_view` once, discover reusable capabilities, and delegate domain execution to the appropriate existing skills. Skip this for trivial requests and direct, well-understood operations. Do not load the full registry into the conversation.'''


def main():
    from agent.prompt_builder import load_soul_md
    live=PROFILE/'SOUL.md'; before=live.read_bytes()
    scratch=PROFILE/'cache'/'scratch'; scratch.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='co-bootstrap-',dir=scratch) as tmp:
        path=Path(tmp)/'SOUL.md'; path.write_bytes(before)
        old=load_soul_md(home_override=Path(tmp)); assert old and BOOTSTRAP not in old
        proposal=before+b'\n\n'+BOOTSTRAP.encode('utf-8')+b'\n'
        path.write_bytes(proposal); loaded=load_soul_md(home_override=Path(tmp))
        assert loaded and loaded.startswith(old.rstrip()) and loaded.count(BOOTSTRAP)==1
        path.write_bytes(before); assert load_soul_md(home_override=Path(tmp))==old
    assert live.read_bytes()==before
    report={'isolated_loader':'passed','revert':'passed','live_unchanged':True,'live_sha256':hashlib.sha256(before).hexdigest(),'automatic_invocation':'not tested; approval required'}
    save(DEFAULT/'evidence'/'integration.json',report); print(report)


if __name__=='__main__': main()
