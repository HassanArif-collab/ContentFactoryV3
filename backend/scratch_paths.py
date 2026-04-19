import sys
import os
from pathlib import Path

# Add the harness package to sys.path
harness_path = Path("g:/Tech/AI Orchestration System/ContentFactoryV3/backend/packages/harness").resolve()
sys.path.append(str(harness_path))

from deerflow.config.paths import get_paths

paths = get_paths()
print(f"BASE_DIR: {paths.base_dir}")
print(f"THREADS_DIR: {paths.base_dir / 'threads'}")
print(f"THREAD_ID_TEST: 969a5e55-d2d2-4377-ab60-01566cdee794")
print(f"outputs_dir: {paths.sandbox_outputs_dir('969a5e55-d2d2-4377-ab60-01566cdee794')}")
