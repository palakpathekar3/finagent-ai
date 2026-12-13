from uuid import UUID

from sqlalchemy import func, select

from backend.database.connection import SessionLocal
from backend.database.models import EnquiryRecord
from backend.models.enquiry import (
    CustomerEnquiry,
    CustomerEnquiryCreate,
    EnquiryStatus,
)


class EnquiryService:
    @staticmethod
    def _to_model(record: EnquiryRecord) -> CustomerEnquiry:
        return CustomerEnquiry(
            enquiry_id=str(record.enquiry_id),
            customer_name=record.customer_name,
            enquiry_type=record.enquiry_type,
            message=record.message,
            requested_amount=record.requested_amount,
            status=record.status,
            created_at=record.created_at,
        )

    def create_enquiry(
        self,
        payload: CustomerEnquiryCreate,
    ) -> CustomerEnquiry:

        with SessionLocal.begin() as db:
            record = EnquiryRecord(**payload.model_dump(mode="json"))

            db.add(record)
            db.flush()
            db.refresh(record)

            return self._to_model(record)

    def get_enquiry(
        self,
        enquiry_id: str,
    ) -> CustomerEnquiry | None:

        try:
            record_id = UUID(enquiry_id)
        except ValueError:
            return None

        with SessionLocal() as db:
            record = db.get(
                EnquiryRecord,
                record_id,
            )

            if record is None:
                return None

            return self._to_model(record)

    def list_enquiries(
        self,
        status: EnquiryStatus | None = None,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[list[CustomerEnquiry], int]:

        with SessionLocal() as db:
            query = select(EnquiryRecord)

            if status is not None:
                query = query.where(EnquiryRecord.status == status.value)

            count_query = select(func.count()).select_from(query.subquery())

            total_items = db.scalar(count_query) or 0

            query = (
                query.order_by(
                    EnquiryRecord.created_at.desc(),
                    EnquiryRecord.enquiry_id.desc(),
                )
                .offset((page - 1) * page_size)
                .limit(page_size)
            )

            records = db.scalars(query).all()

            return [self._to_model(record) for record in records], total_items

    def count_enquiries(self) -> int:
        with SessionLocal() as db:
            return db.scalar(select(func.count()).select_from(EnquiryRecord)) or 0


enquiry_service = EnquiryService()
