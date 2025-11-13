# resource_manager.py
import logging
from contextlib import contextmanager

@contextmanager
def resource_manager():
    """Context manager for resource handling"""
    resources = []
    try:
        yield resources
    finally:
        for resource in resources:
            try:
                if hasattr(resource, 'cleanup'):
                    resource.cleanup()
                elif hasattr(resource, 'close'):
                    resource.close()
            except Exception as e:
                logging.error(f"Error cleaning up resource: {e}")
