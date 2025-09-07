from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from src.repository.contacts import ContactRepository
from src.schemas import ContactModel, ContactUpdate


class ContactService:
    def __init__(self, db: AsyncSession):
        self.contact_repository = ContactRepository(db)

    async def create_contact(self, body: ContactModel):
        return await self.contact_repository.create_contact(body)

    async def get_contacts(self, skip: int, limit: int):
        return await self.contact_repository.get_contacts(skip, limit)

    async def get_contact(self, contact_id: int):
        return await self.contact_repository.get_contact_by_id(contact_id)

    async def update_contact(self, contact_id: int, body: ContactUpdate):
        return await self.contact_repository.update_contact(contact_id, body)

    async def remove_contact(self, contact_id: int):
        await self.contact_repository.remove_contact(contact_id)
        return True

    async def search_contacts(
        self,
        first_name: Optional[str],
        last_name: Optional[str],
        email: Optional[str],
        skip: int,
        limit: int,
    ) -> List[ContactModel]:
        return await self.contact_repository.search_contacts(
            first_name, last_name, email, skip, limit
        )

    async def upcoming_birthdays(self, days_ahead: int) -> List[ContactModel]:
        return await self.contact_repository.upcoming_birthdays(days_ahead)
