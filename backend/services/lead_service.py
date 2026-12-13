from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select

from backend.database.connection import SessionLocal
from backend.database.models import LeadRecord
from backend.models.lead import (
    Lead,
    LeadCreate,
    LeadPriority,
    LeadStatus,
    LeadUpdate,
)


class LeadService:
    @staticmethod
    def _to_model(record: LeadRecord) -> Lead:
        return Lead.model_validate(
            record,
            from_attributes=True,
        )

    def create_lead(
        self,
        payload: LeadCreate,
    ) -> Lead:

        with SessionLocal.begin() as db:
            record = LeadRecord(**payload.model_dump())

            db.add(record)
            db.flush()
            db.refresh(record)

            return self._to_model(record)

    def get_lead(
        self,
        lead_id: UUID,
    ) -> Lead | None:

        with SessionLocal() as db:
            record = db.get(LeadRecord, lead_id)

            if record is None:
                return None

            return self._to_model(record)

    def list_leads(
        self,
        status: LeadStatus | None = None,
        priority: LeadPriority | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[list[Lead], int]:

        with SessionLocal() as db:
            query = select(LeadRecord)

            if status is not None:
                query = query.where(LeadRecord.status == status.value)

            if priority is not None:
                query = query.where(LeadRecord.priority == priority.value)

            count_query = select(func.count()).select_from(query.subquery())

            total_items = db.scalar(count_query) or 0

            query = (
                query.order_by(
                    LeadRecord.created_at.desc(),
                    LeadRecord.lead_id.desc(),
                )
                .offset((page - 1) * page_size)
                .limit(page_size)
            )

            records = db.scalars(query).all()

            return [self._to_model(record) for record in records], total_items

    def update_lead(
        self,
        lead_id: UUID,
        payload: LeadUpdate,
    ) -> Lead | None:

        with SessionLocal.begin() as db:
            record = db.get(
                LeadRecord,
                lead_id,
                with_for_update=True,
            )

            if record is None:
                return None

            update_data = payload.model_dump(exclude_unset=True)

            if not update_data:
                return self._to_model(record)

            current = self._to_model(record)
            merged_data = current.model_dump()
            merged_data.update(update_data)
            merged_data["updated_at"] = datetime.now(UTC)

            validated = Lead.model_validate(merged_data)

            for field in update_data:
                setattr(
                    record,
                    field,
                    getattr(validated, field),
                )

            record.updated_at = validated.updated_at

            db.flush()
            db.refresh(record)

            return self._to_model(record)

    def count_leads(self) -> int:
        with SessionLocal() as db:
            return db.scalar(select(func.count()).select_from(LeadRecord)) or 0


lead_service = LeadService()
