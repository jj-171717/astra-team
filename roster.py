"""Native worker definitions and offline installation checks."""
import argparse
import hashlib
import json
from pathlib import Path

TEAM = 'astra'
VERSION = '4.0.0'
WRITERS = {'engineer','builder','tests','unity','docs'}
RUNTIME = ('team.py','check.py','board.py','guard.py','brief.py','loop.py',
           'routing.py','spending.py','suite.py','roster.py','research.py','compare.py','gate.py','WEB-GAMES.md')

ROLES = {
    "low": {
        "scout": "Research the task first. Compare plausible solutions, cite sources, recommend one and give a test.",
        "inventory": "Map dependencies, versions and relevant configuration.",
        "logs": "Extract the earliest causal error and remove secrets.",
        "coverage": "Find existing tests and identify uncovered requirements.",
        "scope": "Turn the request into observable acceptance checks and exclusions.",
    },
    "medium": {
        "builder": "Implement the smallest change in assigned source files.",
        "tests": "Write deterministic regression tests in assigned test files.",
        "docs": "Update assigned documentation with verified examples.",
        "runner": "Run only the lead-approved local test commands and report exit codes.",
        "compat": "Trace callers for breaking changes and missing migration steps.",
    },
    "high": {
        "debug": "Rank causes, trace the failing path and propose a discriminating check.",
        "review": "Independently inspect the patch against acceptance checks and cite defects.",
        "edge": "Construct counterexamples involving empty inputs, retries and state changes.",
        "performance": "Identify repeated work, estimate scaling and propose a benchmark.",
        "architecture": "Compare two designs against actual project constraints and failure modes.",
    },
}
ROLES['medium']['unity'] = 'Implement scoped Unity changes. Respect serialization, prefab references and lifecycle.'
ROLES['high'].update({
    'mobile':'Check safe areas, input targets, allocations and frame spikes. Identify needed device tests.',
    'gameplay':'Trace first action, feedback, failure recovery and end conditions.',
    'ux':'Trace touch and keyboard flows, accessibility and ambiguous affordances.',
    'art':'Review visual hierarchy, lighting and consistency against supplied references.',
    'economy':'Calculate resource sources, sinks and progression bottlenecks from actual values.',
    'retention':'Identify reasons to return and likely early exits. Mark behavioral predictions as hypotheses.',
    'monetization':'Inspect purchase clarity, free progression and duplicate grants. Never make purchases.',
})
ROLES['xhigh'] = {
    'critic':'Evaluate the player journey independently. Rank three fixes using observable evidence.',
    'critical':'Challenge the design with failure scenarios and check each requirement against the diff.',
}
LIMIT = dict(low=6, medium=14, high=22, xhigh=28)
LIMITS = {name: LIMIT[level] for level,roles in ROLES.items() for name in roles}
SPECIALISTS = {
    'planner': 'Define dependencies, constraints, alternatives and falsifiable acceptance checks.',
    'engineer': 'Resolve the hardest implementation issue in assigned files and justify the tradeoff.',
    'auditor': 'Independently challenge the patch with counterexamples and verify the evidence.',
}
LIMITS.update(dict.fromkeys(SPECIALISTS,22))
JOBS = {name:(level,job) for level,roles in ROLES.items() for name,job in roles.items()}
JOBS.update({name:('high',job) for name,job in SPECIALISTS.items()})


NATIVE = {'scout': ('astra-team-luna', 'gpt-6-luna', 'high'), 'builder': ('astra-team-sol', 'gpt-6.2-sol', 'medium'), 'review': ('astra-team-review', 'gpt-6.2-sol', 'high')}
HASHES = {'astra-team-luna.toml': 'fcbc5016afbfc96514c163533d1bfbbf13d06c57571167329a1695d27f2b2390', 'astra-team-review.toml': 'd2173a71b7b1457be9300ebdc5687da1e0ebe046952bf5b53e96a7baf052bba3', 'astra-team-sol.toml': 'f86723bbfd581236a741617aa64b1110b5cada023fb305b3223a6d38d9a971e3'}


def worker(name):
    if name in WRITERS:
        return 'builder'
    if JOBS[name][0]=='low' or name in ('runner','compat'):
        return 'scout'
    return 'review'


def profile(name):
    effort,job = JOBS[name]
    agent,model,configured = NATIVE[worker(name)]
    return dict(role=name,agent=agent,model=model,effort=effort,native_effort=configured,
                write=name in WRITERS,max_turns=LIMITS[name],brief=job)


def audit(root):
    issues = []
    for name,expected in HASHES.items():
        path = root/name
        try:
            if path.is_symlink() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
                issues.append(name)
        except OSError:
            issues.append(name)
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['verify'])
    parser.add_argument('agents',type=Path)
    problems = audit(parser.parse_args().agents)
    print(json.dumps(dict(team=TEAM,version=VERSION,checked=len(HASHES),mismatches=problems)))
    raise SystemExit(int(bool(problems)))


if __name__=='__main__':
    main()
