import asyncio
import datetime

import aiohttp
from more_itertools import chunked

from models import DbSession, SwapiPeople, close_orm, init_orm

MAX_REQUESTS = 5
DELAY = 2


async def get_people(person_id: int, http_session: aiohttp.ClientSession):
    response = await http_session.get(f"https://www.swapi.tech/api/people/{person_id}/")
    json_data = await response.json()
    return json_data


async def insert_result(person_data: dict):
    """Вставка данных в БД"""
    if not person_data:
        return
    
    async with DbSession() as session:
        person = SwapiPeople(
            id=person_data['id'],
            birth_year=person_data['birth_year'],
            eye_color=person_data['eye_color'],
            gender=person_data['gender'],
            hair_color=person_data['hair_color'],
            homeworld=person_data['homeworld'],
            mass=person_data['mass'],
            name=person_data['name'],
            skin_color=person_data['skin_color'],
        )
        session.add(person)
        await session.commit()

def extract_person(person_data: dict) -> dict:
    """Извлекает данные о персонаже"""
    if not person_data or 'result' not in person_data or 'properties' not in person_data['result']:
        return None
    
    properties = person_data['result']['properties']
    
    return {
        'id': int(person_data['result']['uid']),
        'birth_year': properties.get('birth_year', ''),
        'eye_color': properties.get('eye_color', ''),
        'gender': properties.get('gender', ''),
        'hair_color': properties.get('hair_color', ''),
        'homeworld': properties.get('homeworld', ''),
        'mass': properties.get('mass', ''),
        'name': properties.get('name', ''),
        'skin_color': properties.get('skin_color', ''),
    }


async def process_chunk(chunk_i: list, http_session: aiohttp.ClientSession):
    """Обработка chunk"""
    
    coro = [get_people(chunk, http_session) for chunk in chunk_i]
    results = await asyncio.gather(*coro)
    
    people = [extract_person(result) for result in results]
    
    insert_coro = [insert_result(person) for person in people if person]
    await asyncio.gather(*insert_coro)

async def main():
    await init_orm()
    async with aiohttp.ClientSession() as http_session:
        tasks = []
        for chunk_i in chunked(range(1, 101), MAX_REQUESTS):
            task = asyncio.create_task(process_chunk(chunk_i, http_session))
            tasks.append(task)
        
        # Ожидаем завершения всех задач
        await asyncio.gather(*tasks)
        await asyncio.sleep(DELAY)
    
    await close_orm()
        
        
asyncio.run(main())



