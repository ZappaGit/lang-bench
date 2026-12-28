"""Registry of implementations shared by the test runner, build script and benchmark.

Every command runs with the repository root as its working directory.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# name -> command prefix. The input file and the N argument are appended.
IMPLS = {
    "python": ["python3", "impl/python/wf.py"],
    "cpp": ["impl/cpp/wf"],
    "rust": ["impl/rust/wf"],
    "node": ["node", "impl/node/wf.js"],
    "java": ["java", "-cp", "impl/java", "WordFreq"],
    "ruby": ["ruby", "impl/ruby/wf.rb"],
}

# Binaries that must exist before tests or benchmarks can run.
BUILT_ARTIFACTS = {
    "cpp": "impl/cpp/wf",
    "rust": "impl/rust/wf",
    "java": "impl/java/WordFreq.class",
}
