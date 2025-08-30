"""
MCP Error Handling

This module provides comprehensive error handling for MCP operations,
including custom exceptions, error recovery mechanisms, and graceful degradation.
"""

import asyncio
from typing import Optional, Dict, Any, Callable, Type
from dataclasses import dataclass
from loguru import logger
import traceback


class MCPError(Exception):
    """Base exception for all MCP-related errors."""
    
    def __init__(self, message: str, server_name: Optional[str] = None, 
                 details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.server_name = server_name
        self.details = details or {}
        self.timestamp = asyncio.get_event_loop().time()


class MCPConnectionError(MCPError):
    """Raised when there are connection issues with an MCP server."""
    pass


class MCPTimeoutError(MCPError):
    """Raised when an MCP operation times out."""
    pass


class MCPServerError(MCPError):
    """Raised when an MCP server returns an error response."""
    
    def __init__(self, message: str, server_name: Optional[str] = None,
                 error_code: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, server_name, details)
        self.error_code = error_code


class MCPValidationError(MCPError):
    """Raised when MCP request or response validation fails."""
    pass


@dataclass
class ErrorRecoveryPolicy:
    """Defines how to handle specific types of errors."""
    
    max_retries: int = 3
    retry_delay: float = 1.0
    exponential_backoff: bool = True
    fallback_servers: Optional[list] = None
    ignore_error: bool = False
    custom_handler: Optional[Callable] = None


class MCPErrorHandler:
    """
    Centralized error handling and recovery for MCP operations.
    
    Provides retry logic, fallback mechanisms, and graceful degradation
    when MCP servers are unavailable or malfunctioning.
    """
    
    def __init__(self):
        self.error_policies: Dict[Type[Exception], ErrorRecoveryPolicy] = {
            MCPConnectionError: ErrorRecoveryPolicy(
                max_retries=3,
                retry_delay=2.0,
                exponential_backoff=True
            ),
            MCPTimeoutError: ErrorRecoveryPolicy(
                max_retries=2,
                retry_delay=1.0,
                exponential_backoff=False
            ),
            MCPServerError: ErrorRecoveryPolicy(
                max_retries=1,
                retry_delay=0.5,
                exponential_backoff=False
            ),
            MCPValidationError: ErrorRecoveryPolicy(
                max_retries=0,
                ignore_error=False
            )
        }
        
        self.error_counts: Dict[str, int] = {}
        self.server_health: Dict[str, bool] = {}
    
    def register_policy(self, error_type: Type[Exception], policy: ErrorRecoveryPolicy):
        """Register a custom error recovery policy for a specific error type."""
        self.error_policies[error_type] = policy
    
    async def handle_error(self, error: Exception, server_name: str, 
                          operation: str, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        Handle an error according to the configured policies.
        
        Args:
            error: The exception that occurred
            server_name: Name of the MCP server where the error occurred
            operation: Name of the operation that failed
            context: Additional context information
            
        Returns:
            True if the operation should be retried, False otherwise
        """
        error_key = f"{server_name}:{operation}"
        
        # Increment error count
        self.error_counts[error_key] = self.error_counts.get(error_key, 0) + 1
        
        # Log the error
        logger.error(
            f"MCP error in {server_name} during {operation}: {error}",
            extra={
                "server_name": server_name,
                "operation": operation,
                "error_type": type(error).__name__,
                "error_count": self.error_counts[error_key],
                "context": context
            }
        )
        
        # Update server health status
        self.server_health[server_name] = False
        
        # Get recovery policy
        policy = self._get_policy_for_error(error)
        
        # Check if we should ignore this error
        if policy.ignore_error:
            logger.info(f"Ignoring error for {server_name}:{operation} as per policy")
            return False
        
        # Check if we've exceeded retry limit
        if self.error_counts[error_key] > policy.max_retries:
            logger.warning(
                f"Max retries ({policy.max_retries}) exceeded for {server_name}:{operation}"
            )
            return False
        
        # Calculate retry delay
        delay = self._calculate_retry_delay(policy, self.error_counts[error_key])
        
        logger.info(
            f"Retrying {server_name}:{operation} in {delay}s "
            f"(attempt {self.error_counts[error_key]}/{policy.max_retries})"
        )
        
        # Wait before retry
        await asyncio.sleep(delay)
        
        return True
    
    def _get_policy_for_error(self, error: Exception) -> ErrorRecoveryPolicy:
        """Get the recovery policy for a specific error type."""
        error_type = type(error)
        
        # Check for exact match first
        if error_type in self.error_policies:
            return self.error_policies[error_type]
        
        # Check for parent class matches
        for policy_type, policy in self.error_policies.items():
            if issubclass(error_type, policy_type):
                return policy
        
        # Return default policy
        return ErrorRecoveryPolicy()
    
    def _calculate_retry_delay(self, policy: ErrorRecoveryPolicy, attempt: int) -> float:
        """Calculate the delay before retry based on the policy."""
        delay = policy.retry_delay
        
        if policy.exponential_backoff:
            delay *= (2 ** (attempt - 1))
        
        return delay
    
    def reset_error_count(self, server_name: str, operation: str):
        """Reset the error count for a specific server and operation."""
        error_key = f"{server_name}:{operation}"
        if error_key in self.error_counts:
            del self.error_counts[error_key]
    
    def mark_server_healthy(self, server_name: str):
        """Mark a server as healthy and reset its error counts."""
        self.server_health[server_name] = True
        
        # Reset all error counts for this server
        keys_to_remove = [key for key in self.error_counts.keys() if key.startswith(f"{server_name}:")]
        for key in keys_to_remove:
            del self.error_counts[key]
        
        logger.info(f"Marked server {server_name} as healthy")
    
    def is_server_healthy(self, server_name: str) -> bool:
        """Check if a server is considered healthy."""
        return self.server_health.get(server_name, True)
    
    def get_error_summary(self) -> Dict[str, Any]:
        """Get a summary of all errors encountered."""
        server_errors = {}
        
        for error_key, count in self.error_counts.items():
            server_name, operation = error_key.split(":", 1)
            
            if server_name not in server_errors:
                server_errors[server_name] = {
                    "total_errors": 0,
                    "operations": {},
                    "healthy": self.is_server_healthy(server_name)
                }
            
            server_errors[server_name]["total_errors"] += count
            server_errors[server_name]["operations"][operation] = count
        
        return {
            "servers": server_errors,
            "total_servers_with_errors": len(server_errors),
            "healthy_servers": sum(1 for health in self.server_health.values() if health)
        }


class MCPCircuitBreaker:
    """
    Circuit breaker pattern implementation for MCP servers.
    
    Prevents cascading failures by temporarily disabling servers
    that are consistently failing.
    """
    
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        
        # Track server states: "closed", "open", "half-open"
        self.server_states: Dict[str, str] = {}
        self.failure_counts: Dict[str, int] = {}
        self.last_failure_times: Dict[str, float] = {}
    
    def can_execute(self, server_name: str) -> bool:
        """Check if operations can be executed on the given server."""
        current_time = asyncio.get_event_loop().time()
        state = self.server_states.get(server_name, "closed")
        
        if state == "closed":
            return True
        
        if state == "open":
            # Check if recovery timeout has passed
            last_failure = self.last_failure_times.get(server_name, 0)
            if current_time - last_failure > self.recovery_timeout:
                self.server_states[server_name] = "half-open"
                logger.info(f"Circuit breaker for {server_name} entering half-open state")
                return True
            return False
        
        if state == "half-open":
            return True
        
        return False
    
    def record_success(self, server_name: str):
        """Record a successful operation."""
        self.failure_counts[server_name] = 0
        self.server_states[server_name] = "closed"
        
        if server_name in self.last_failure_times:
            del self.last_failure_times[server_name]
        
        logger.debug(f"Circuit breaker for {server_name} reset to closed state")
    
    def record_failure(self, server_name: str):
        """Record a failed operation."""
        current_time = asyncio.get_event_loop().time()
        
        self.failure_counts[server_name] = self.failure_counts.get(server_name, 0) + 1
        self.last_failure_times[server_name] = current_time
        
        if self.failure_counts[server_name] >= self.failure_threshold:
            self.server_states[server_name] = "open"
            logger.warning(
                f"Circuit breaker for {server_name} opened after {self.failure_counts[server_name]} failures"
            )
        else:
            logger.debug(
                f"Circuit breaker failure count for {server_name}: {self.failure_counts[server_name]}"
            )
    
    def get_server_state(self, server_name: str) -> str:
        """Get the current state of the circuit breaker for a server."""
        return self.server_states.get(server_name, "closed")
    
    def force_open(self, server_name: str):
        """Manually open the circuit breaker for a server."""
        self.server_states[server_name] = "open"
        self.last_failure_times[server_name] = asyncio.get_event_loop().time()
        logger.info(f"Circuit breaker for {server_name} manually opened")
    
    def force_close(self, server_name: str):
        """Manually close the circuit breaker for a server."""
        self.server_states[server_name] = "closed"
        self.failure_counts[server_name] = 0
        
        if server_name in self.last_failure_times:
            del self.last_failure_times[server_name]
        
        logger.info(f"Circuit breaker for {server_name} manually closed")


def create_mcp_error(error_type: str, message: str, server_name: Optional[str] = None,
                    details: Optional[Dict[str, Any]] = None) -> MCPError:
    """
    Factory function to create appropriate MCP error instances.
    
    Args:
        error_type: Type of error ("connection", "timeout", "server", "validation")
        message: Error message
        server_name: Name of the MCP server
        details: Additional error details
        
    Returns:
        Appropriate MCPError subclass instance
    """
    error_classes = {
        "connection": MCPConnectionError,
        "timeout": MCPTimeoutError,
        "server": MCPServerError,
        "validation": MCPValidationError
    }
    
    error_class = error_classes.get(error_type, MCPError)
    return error_class(message, server_name, details)


async def with_error_handling(operation_name: str, server_name: str, 
                             error_handler: MCPErrorHandler,
                             operation_func: Callable, *args, **kwargs) -> Any:
    """
    Execute an operation with error handling and retry logic.
    
    Args:
        operation_name: Name of the operation being performed
        server_name: Name of the MCP server
        error_handler: Error handler instance
        operation_func: Function to execute
        *args, **kwargs: Arguments to pass to the operation function
        
    Returns:
        Result of the operation
        
    Raises:
        MCPError: If the operation fails after all retries
    """
    while True:
        try:
            result = await operation_func(*args, **kwargs)
            # Reset error count on success
            error_handler.reset_error_count(server_name, operation_name)
            error_handler.mark_server_healthy(server_name)
            return result
        
        except Exception as e:
            # Convert to MCPError if needed
            if not isinstance(e, MCPError):
                mcp_error = MCPError(str(e), server_name, {"original_error": str(e)})
            else:
                mcp_error = e
            
            # Handle the error
            should_retry = await error_handler.handle_error(
                mcp_error, server_name, operation_name
            )
            
            if not should_retry:
                raise mcp_error