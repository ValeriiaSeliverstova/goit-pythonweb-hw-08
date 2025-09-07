from typing import List, Optional

from sqlalchemy import select, and_, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta, date

from src.database.models import Contact
from src.schemas import ContactModel, ContactUpdate


class ContactRepository:
    def __init__(self, session: AsyncSession):
        self.db = session

    async def get_contacts(self, skip: int = 0, limit: int = 100) -> List[Contact]:
        stmt = select(Contact).offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_contact_by_id(self, contact_id: int) -> Contact | None:
        stmt = select(Contact).filter_by(id=contact_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_contact(self, body: ContactModel) -> Contact:
        data = body.model_dump(
            exclude_unset=True, exclude={"id", "created_at", "updated_at"}
        )
        contact = Contact(**data)
        self.db.add(contact)  # add() is sync; no await
        await self.db.commit()
        await self.db.refresh(contact)  # load DB-generated fields
        return contact

    async def remove_contact(self, contact_id: int) -> Contact | None:
        contact = await self.get_contact_by_id(contact_id)
        if not contact:
            return None
        await self.db.delete(contact)
        await self.db.commit()
        return contact

    async def update_contact(
        self, contact_id: int, body: ContactUpdate
    ) -> Contact | None:
        contact = await self.get_contact_by_id(contact_id)
        if not contact:
            return None

        data = body.model_dump(
            exclude_unset=True, exclude={"id", "created_at", "updated_at"}
        )
        for key, value in data.items():
            setattr(contact, key, value)

        try:
            await self.db.commit()
        except IntegrityError:
            await self.db.rollback()
            raise

        await self.db.refresh(contact)
        return contact

    async def search_contacts(
        self,
        first_name: Optional[str],
        last_name: Optional[str],
        email: Optional[str],
        skip: int,
        limit: int,
    ) -> List[Contact]:
        stmt = select(Contact)
        conditions = []
        if first_name:
            conditions.append(Contact.first_name.ilike(f"%{first_name.strip()}%"))
        if last_name:
            conditions.append(Contact.last_name.ilike(f"%{last_name.strip()}%"))
        if email:
            conditions.append(Contact.email.ilike(f"%{email.strip()}%"))

        if conditions:
            stmt = stmt.where(and_(*conditions))

        stmt = stmt.offset(skip).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def upcoming_birthdays(self, days: int = 7) -> List[Contact]:
        today = date.today()
        end = today + timedelta(days=days)

        # zero-padded month+day keys for easy lexicographic comparison
        start_key = today.strftime("%m%d")
        end_key = end.strftime("%m%d")

        # Postgres: to_char(date, 'MMDD')
        key = func.to_char(Contact.birthday, "MMDD")

        stmt = select(Contact).where(Contact.birthday.is_not(None))
        if start_key <= end_key:
            # window stays within the same year
            stmt = stmt.where(key.between(start_key, end_key))
        else:
            # window crosses New Year (e.g., Dec 28 → Jan 04)
            stmt = stmt.where(or_(key >= start_key, key <= end_key))

        stmt = stmt.order_by(key)
        result = await self.db.execute(stmt)
        return result.scalars().all()
