"""Kafka Producer Service."""

import json
import logging
from typing import Optional

from aiokafka import AIOKafkaProducer

from src.core.config import settings

logger = logging.getLogger(__name__)


class KafkaProducer:
    """Kafka producer service."""
    
    def __init__(self):
        """Initialize Kafka producer."""
        self.producer: Optional[AIOKafkaProducer] = None
    
    async def connect(self) -> None:
        """Connect to Kafka."""
        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=settings.kafka_bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            )
            await self.producer.start()
            logger.info("Kafka producer connected")
        except Exception as e:
            logger.error(f"Failed to connect to Kafka: {e}")
            raise
    
    async def disconnect(self) -> None:
        """Disconnect from Kafka."""
        if self.producer:
            await self.producer.stop()
            logger.info("Kafka producer disconnected")
    
    async def send_event(
        self,
        topic: str,
        event_data: dict,
        key: Optional[str] = None,
    ) -> None:
        """Send event to Kafka topic."""
        if not self.producer:
            logger.warning("Kafka producer not connected")
            return
        
        try:
            await self.producer.send_and_wait(
                topic,
                value=event_data,
                key=key.encode() if key else None,
            )
            logger.debug(f"Event sent to {topic}: {event_data}")
        except Exception as e:
            logger.error(f"Failed to send Kafka event: {e}")
