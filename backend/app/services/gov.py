import asyncio


class GovService:
    async def sync_all(self):
        # Placeholder: simulate KCC/ICAR sync
        await asyncio.sleep(0.1)
        return {"kcc": "synced", "icar": "synced"}

