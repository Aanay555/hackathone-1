"""Batch operation service for chapter generation and processing (T052).

Orchestrates:
- Sequential or parallel chapter generation
- Progress tracking and reporting
- Error handling and recovery
- Result aggregation and statistics
"""

import logging
import asyncio
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

logger = logging.getLogger(__name__)


class BatchStatus(str, Enum):
    """Status of batch operation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class ItemStatus(str, Enum):
    """Status of individual item in batch."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class BatchItem:
    """Represents a single item in batch operation."""
    id: str
    title: str
    input_data: Dict[str, Any]
    status: ItemStatus = ItemStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration_seconds: float = 0.0

    @property
    def is_complete(self) -> bool:
        """Check if item is complete."""
        return self.status in [ItemStatus.COMPLETED, ItemStatus.FAILED, ItemStatus.SKIPPED]

    @property
    def is_successful(self) -> bool:
        """Check if item succeeded."""
        return self.status == ItemStatus.COMPLETED


@dataclass
class BatchOperation:
    """Represents a batch operation with multiple items."""
    id: str
    name: str
    items: List[BatchItem] = field(default_factory=list)
    status: BatchStatus = BatchStatus.PENDING
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    total_duration_seconds: float = 0.0
    error_message: Optional[str] = None

    @property
    def progress_percentage(self) -> float:
        """Calculate progress percentage (0-100)."""
        if not self.items:
            return 0.0
        completed = sum(1 for item in self.items if item.is_complete)
        return (completed / len(self.items)) * 100

    @property
    def success_rate(self) -> float:
        """Calculate success rate (0-1)."""
        if not self.items:
            return 0.0
        successful = sum(1 for item in self.items if item.is_successful)
        return successful / len(self.items) if self.items else 0.0

    @property
    def completion_summary(self) -> Dict[str, int]:
        """Get summary of completion status."""
        return {
            "total": len(self.items),
            "completed": sum(1 for i in self.items if i.status == ItemStatus.COMPLETED),
            "failed": sum(1 for i in self.items if i.status == ItemStatus.FAILED),
            "skipped": sum(1 for i in self.items if i.status == ItemStatus.SKIPPED),
            "pending": sum(1 for i in self.items if i.status == ItemStatus.PENDING),
            "processing": sum(1 for i in self.items if i.status == ItemStatus.PROCESSING),
        }


class BatchService:
    """Service for batch operations and bulk processing."""

    def __init__(self, generator_service, max_concurrent: int = 3):
        """Initialize batch service.

        Args:
            generator_service: Service for generating individual items
            max_concurrent: Maximum concurrent operations
        """
        self.generator_service = generator_service
        self.max_concurrent = max_concurrent
        self.operations: Dict[str, BatchOperation] = {}

    async def create_batch(
        self,
        batch_id: str,
        batch_name: str,
        items_data: List[Dict[str, Any]]
    ) -> BatchOperation:
        """Create a new batch operation.

        Args:
            batch_id: Unique batch identifier
            batch_name: Human-readable batch name
            items_data: List of item configurations

        Returns:
            BatchOperation object
        """
        batch = BatchOperation(
            id=batch_id,
            name=batch_name,
            items=[
                BatchItem(
                    id=f"{batch_id}-{i}",
                    title=item.get("title", f"Item {i}"),
                    input_data=item
                )
                for i, item in enumerate(items_data)
            ]
        )

        self.operations[batch_id] = batch
        logger.info(f"Created batch {batch_id} with {len(batch.items)} items")

        return batch

    async def generate_batch(
        self,
        batch_id: str,
        progress_callback: Optional[Callable] = None,
        max_concurrent: Optional[int] = None
    ) -> BatchOperation:
        """Generate chapters for entire batch.

        Implements sequential or concurrent processing with:
        - Progress tracking
        - Error handling and recovery
        - Result aggregation

        Args:
            batch_id: Batch operation ID
            progress_callback: Optional callback for progress updates
            max_concurrent: Override default max concurrent

        Returns:
            Updated BatchOperation with results
        """
        if batch_id not in self.operations:
            raise ValueError(f"Batch {batch_id} not found")

        batch = self.operations[batch_id]
        batch.status = BatchStatus.IN_PROGRESS
        batch.start_time = datetime.now()

        if progress_callback:
            await self._call_callback(progress_callback, batch)

        max_concurrent = max_concurrent or self.max_concurrent

        try:
            # Process items concurrently
            semaphore = asyncio.Semaphore(max_concurrent)

            async def process_with_semaphore(item):
                async with semaphore:
                    return await self._process_item(item, progress_callback)

            tasks = [process_with_semaphore(item) for item in batch.items]
            await asyncio.gather(*tasks, return_exceptions=True)

            batch.status = BatchStatus.COMPLETED

        except Exception as e:
            batch.status = BatchStatus.FAILED
            batch.error_message = str(e)
            logger.error(f"Batch {batch_id} failed: {e}")

        batch.end_time = datetime.now()
        batch.total_duration_seconds = (
            batch.end_time - batch.start_time
        ).total_seconds()

        if progress_callback:
            await self._call_callback(progress_callback, batch)

        return batch

    async def _process_item(
        self,
        item: BatchItem,
        progress_callback: Optional[Callable] = None
    ) -> None:
        """Process a single batch item.

        Args:
            item: BatchItem to process
            progress_callback: Optional progress callback
        """
        try:
            item.status = ItemStatus.PROCESSING
            item.start_time = datetime.now()

            # Generate chapter using generator service
            result = await self.generator_service.generate(
                topic=item.input_data.get("topic"),
                num_sections=item.input_data.get("num_sections", 5),
                include_examples=item.input_data.get("include_examples", True)
            )

            item.result = result
            item.status = ItemStatus.COMPLETED

        except Exception as e:
            item.status = ItemStatus.FAILED
            item.error = str(e)
            logger.error(f"Failed to process item {item.id}: {e}")

        finally:
            item.end_time = datetime.now()
            if item.start_time:
                item.duration_seconds = (
                    item.end_time - item.start_time
                ).total_seconds()

    async def _call_callback(
        self,
        callback: Callable,
        batch: BatchOperation
    ) -> None:
        """Call progress callback safely.

        Args:
            callback: Callback function
            batch: Current batch operation
        """
        try:
            if asyncio.iscoroutinefunction(callback):
                await callback(batch)
            else:
                callback(batch)
        except Exception as e:
            logger.warning(f"Progress callback error: {e}")

    def get_batch(self, batch_id: str) -> Optional[BatchOperation]:
        """Get batch operation by ID.

        Args:
            batch_id: Batch operation ID

        Returns:
            BatchOperation or None
        """
        return self.operations.get(batch_id)

    def get_batch_stats(self, batch_id: str) -> Dict[str, Any]:
        """Get statistics for batch operation.

        Args:
            batch_id: Batch operation ID

        Returns:
            Statistics dictionary
        """
        batch = self.get_batch(batch_id)
        if not batch:
            return {}

        summary = batch.completion_summary
        total_duration = batch.total_duration_seconds

        return {
            "batch_id": batch.id,
            "batch_name": batch.name,
            "status": batch.status.value,
            "progress": round(batch.progress_percentage, 1),
            "completion_summary": summary,
            "success_rate": round(batch.success_rate * 100, 1),
            "total_duration_seconds": round(total_duration, 2),
            "average_item_duration": (
                round(total_duration / len(batch.items), 2)
                if batch.items else 0
            ),
            "items_per_second": (
                round(len(batch.items) / total_duration, 2)
                if total_duration > 0 else 0
            ),
            "error_message": batch.error_message
        }

    def list_batches(self, status: Optional[BatchStatus] = None) -> List[Dict[str, Any]]:
        """List all batch operations, optionally filtered by status.

        Args:
            status: Optional status filter

        Returns:
            List of batch information dictionaries
        """
        batches = []

        for batch in self.operations.values():
            if status and batch.status != status:
                continue

            batches.append({
                "id": batch.id,
                "name": batch.name,
                "status": batch.status.value,
                "item_count": len(batch.items),
                "progress": round(batch.progress_percentage, 1),
                "success_rate": round(batch.success_rate * 100, 1),
            })

        return batches

    async def retry_failed_items(
        self,
        batch_id: str,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, int]:
        """Retry failed items in batch.

        Args:
            batch_id: Batch operation ID
            progress_callback: Optional progress callback

        Returns:
            Stats on retry results
        """
        batch = self.get_batch(batch_id)
        if not batch:
            raise ValueError(f"Batch {batch_id} not found")

        failed_items = [item for item in batch.items if item.status == ItemStatus.FAILED]

        if not failed_items:
            return {"retried": 0, "succeeded": 0, "failed": 0}

        # Reset failed items to pending
        for item in failed_items:
            item.status = ItemStatus.PENDING
            item.result = None
            item.error = None

        # Re-process
        await self.generate_batch(batch_id, progress_callback)

        # Calculate results
        succeeded = sum(1 for item in failed_items if item.status == ItemStatus.COMPLETED)
        still_failed = sum(1 for item in failed_items if item.status == ItemStatus.FAILED)

        return {
            "retried": len(failed_items),
            "succeeded": succeeded,
            "failed": still_failed
        }

    def cancel_batch(self, batch_id: str) -> bool:
        """Cancel a batch operation.

        Args:
            batch_id: Batch operation ID

        Returns:
            True if cancelled, False if not found
        """
        batch = self.get_batch(batch_id)
        if not batch:
            return False

        batch.status = BatchStatus.CANCELLED
        logger.info(f"Cancelled batch {batch_id}")
        return True

    def get_failed_items(self, batch_id: str) -> List[BatchItem]:
        """Get all failed items from batch.

        Args:
            batch_id: Batch operation ID

        Returns:
            List of failed BatchItems
        """
        batch = self.get_batch(batch_id)
        if not batch:
            return []

        return [item for item in batch.items if item.status == ItemStatus.FAILED]

    def export_results(
        self,
        batch_id: str,
        include_errors: bool = True
    ) -> List[Dict[str, Any]]:
        """Export batch results.

        Args:
            batch_id: Batch operation ID
            include_errors: Whether to include error details

        Returns:
            List of result dictionaries
        """
        batch = self.get_batch(batch_id)
        if not batch:
            return []

        results = []

        for item in batch.items:
            result_dict = {
                "id": item.id,
                "title": item.title,
                "status": item.status.value,
                "duration_seconds": item.duration_seconds,
            }

            if item.is_successful:
                result_dict["result"] = item.result

            if include_errors and item.error:
                result_dict["error"] = item.error

            results.append(result_dict)

        return results
