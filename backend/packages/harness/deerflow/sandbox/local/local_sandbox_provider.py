import logging
from pathlib import Path

from deerflow.sandbox.local.local_sandbox import LocalSandbox, PathMapping
from deerflow.sandbox.sandbox import Sandbox
from deerflow.sandbox.sandbox_provider import SandboxProvider

logger = logging.getLogger(__name__)

_sandboxes: dict[str, LocalSandbox] = {}


class LocalSandboxProvider(SandboxProvider):
    uses_thread_data_mounts = True

    def __init__(self):
        """Initialize the local sandbox provider."""
        pass

    def _get_thread_mappings(self, thread_id: str) -> list[PathMapping]:
        """
        Create path mappings for a specific thread, including its user-data directories.
        """
        mappings: list[PathMapping] = []
        try:
            from deerflow.config import get_app_config
            from deerflow.config.paths import get_paths

            config = get_app_config()
            paths = get_paths()

            # 1. Map skills container path to local skills directory
            skills_path = config.skills.get_skills_path()
            container_path = config.skills.container_path
            if skills_path.exists():
                mappings.append(PathMapping(container_path=container_path, local_path=str(skills_path), read_only=True))

            # 2. Map thread-specific user-data directories
            user_data_root = paths.sandbox_user_data_dir(thread_id)
            mappings.append(PathMapping(
                container_path="/mnt/user-data",
                local_path=str(user_data_root),
                read_only=False
            ))

            # 3. Map ACP workspace
            acp_dir = paths.acp_workspace_dir(thread_id)
            if acp_dir.exists():
                mappings.append(PathMapping(
                    container_path="/mnt/acp-workspace",
                    local_path=str(acp_dir),
                    read_only=True
                ))

            # 4. Map custom mounts from sandbox config
            _RESERVED_CONTAINER_PREFIXES = [container_path, "/mnt/acp-workspace", "/mnt/user-data"]
            sandbox_config = config.sandbox
            if sandbox_config and sandbox_config.mounts:
                for mount in sandbox_config.mounts:
                    host_path = Path(mount.host_path)
                    container_path_mount = mount.container_path.rstrip("/") or "/"
                    if host_path.is_absolute() and container_path_mount.startswith("/"):
                        if not any(container_path_mount == p or container_path_mount.startswith(p + "/") for p in _RESERVED_CONTAINER_PREFIXES):
                            if host_path.exists():
                                mappings.append(PathMapping(
                                    container_path=container_path_mount,
                                    local_path=str(host_path.resolve()),
                                    read_only=mount.read_only,
                                ))
        except Exception as e:
            logger.warning("Could not setup thread mappings for %s: %s", thread_id, e, exc_info=True)

        return mappings

    def acquire(self, thread_id: str | None = None) -> str:
        global _sandboxes
        tid = thread_id or "default"
        if tid not in _sandboxes:
            mappings = self._get_thread_mappings(tid) if tid != "default" else []
            _sandboxes[tid] = LocalSandbox(tid, path_mappings=mappings)
        return _sandboxes[tid].id

    def get(self, sandbox_id: str) -> Sandbox | None:
        global _sandboxes
        return _sandboxes.get(sandbox_id)

    def release(self, sandbox_id: str) -> None:
        global _sandboxes
        if sandbox_id in _sandboxes:
            del _sandboxes[sandbox_id]
