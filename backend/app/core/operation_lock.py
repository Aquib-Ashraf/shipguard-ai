import asyncio


# Shared by browser-intensive API operations.
#
# This lock is process-local. All participating
# endpoints must use the same lock instance.
#
# Internal services must not acquire this lock
# again when called by the scan orchestrator.

operation_lock = asyncio.Lock()
