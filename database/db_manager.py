import aiosqlite
from typing import List, Optional
from database.models import SlangWord

DB_NAME = "slang.db"

INITIAL_DATA = [
    ("Преп (Prep)", "Академический", "Подготовительный курс английского языка.", "Англ. Prep(aratory)"),
    ("Эдвайзер (Advisor)", "Академический", "Куратор, одобряющий регистрацию на курсы.", "Англ. Advisor"),
    ("Пререк (Prerequisite)", "Академический", "Обязательный предмет-предшественник.", "Англ. Prerequisite"),
    ("Силабус (Syllabus)", "Академический", "План и правила учебного курса.", "Англ. Syllabus"),
    ("Грейд (Grade)", "Академический", "Итоговая оценка по предмету.", "Англ. Grade"),
    ("Транскрипт (Transcript)", "Академический", "Документ со всеми выставленными оценками.", "Англ. Transcript"),
    ("Портал", "Академический", "Внутренняя информационная система my.sdu.edu.kz.", "Общий термин"),
    ("Withdrawal (W)", "Академический", "Официальный отказ от курса в середине семестра.", "Англ. Withdrawal"),
    ("Дроп (Drop)", "Академический", "Удаление предмета из расписания в начале семестра.", "Англ. Drop"),
    ("Эндтерм (Endterm)", "Академический", "Второй рубежный контроль перед итоговым экзаменом.", "Англ. Endterm"),
    ("Мидка (Midterm)", "Академический", "Первый рубежный контроль (экзамен) в середине семестра.", "Англ. Midterm"),
    ("Файнал (Final)", "Академический", "Итоговый экзамен по завершении курса.", "Англ. Final"),
    ("Аттенданс (Attendance)", "Академический", "Учет посещаемости занятий.", "Англ. Attendance"),
    ("Абсенс (Absence)", "Академический", "Пропуск учебного занятия.", "Англ. Absence"),
    ("Ретейк (Retake)", "Академический", "Повторное платное прохождение курса после неудачи.", "Англ. Retake"),
    ("Асаймент (Assignment)", "Академический", "Домашнее задание или учебный проект.", "Англ. Assignment"),
    ("Сабмишн (Submission)", "Академический", "Сдача выполненной работы на проверку.", "Англ. Submission"),
    ("Куиз (Quiz)", "Академический", "Короткий проверочный тест.", "Англ. Quiz"),
    ("Бонус пойнт (Bonus point)", "Академический", "Дополнительные баллы к оценке.", "Англ. Bonus point"),
    ("Office hours", "Академический", "Выделенное время для консультаций с преподавателем.", "Англ. Office hours"),
    ("Летник", "Академический", "Летний (дополнительный) учебный семестр.", "Рус. сленг"),
    ("GPA", "Академический", "Средний балл академической успеваемости.", "Англ. Grade Point Average"),
    ("Пробишн (Probation)", "Академический", "Академический испытательный срок из-за низких оценок.", "Англ. Probation"),
    ("Инкомплит (Incomplete)", "Академический", "Незавершенный грейд (требует досдачи).", "Англ. Incomplete"),
    ("Префка", "Академический", "Префайнал грейд (балл, накопленный до экзамена).", "Англ. Pre-final + суффикс"),
    ("Мудл", "Академический", "Образовательная платформа (LMS) для обучения.", "Англ. Moodle"),
    ("Пререквизит", "Академический", "Обязательный предмет-предшественник (полная форма).", "Англ. Prerequisite"),
    ("Кредит", "Академический", "Единица измерения учебной нагрузки.", "Англ. Credit"),
    ("Проктор", "Академический", "Наблюдатель на экзамене, следящий за честностью.", "Англ. Proctor"),
    ("Фрешмен", "Академический", "Студент первого курса.", "Англ. Freshman"),
    ("Сеньор", "Академический", "Студент выпускного (четвертого) курса.", "Англ. Senior"),
    ("Чалышу / Чалышма", "Сленг (TR/КТЛ)", "Усердная учеба, интенсивная подготовка.", "Тур. çalışmak"),
    ("Изин", "Сленг (TR/КТЛ)", "Разрешение на выход или пропуск занятия/мероприятия.", "Тур. izin"),
    ("Ухувет", "Сленг (TR/КТЛ)", "Атмосфера братства, единства и взаимоподдержки.", "Тур. uhuvvet"),
    ("Аби / Абишка", "Сленг (TR/КТЛ)", "Уважительное обращение к старшему брату или наставнику.", "Тур. abi"),
    ("Абла", "Сленг (TR/КТЛ)", "Уважительное обращение к старшей сестре.", "Тур. abla"),
    ("Дуа", "Сленг (TR/КТЛ)", "Пожелание удачи, молитва перед важным событием.", "Араб./Тур. dua"),
    ("Хайырлысы", "Сленг (TR/КТЛ)", "Фаталистичное выражение «всё к лучшему».", "Тур. hayırlısı"),
    ("Сохбет", "Сленг (TR/КТЛ)", "Душевная беседа, духовное или наставническое общение.", "Тур. sohbet"),
    ("Мюбарак", "Сленг (TR/КТЛ)", "Поздравление с праздником или важным событием.", "Араб./Тур. mübarek"),
    ("Ред Хол (Red Hall)", "Локации", "Главный актовый зал университета.", "Англ. Red Hall"),
    ("Сду лайф (SDU Life)", "Локации", "Спортивно-культурный центр, отдельное здание рядом с главным кампусом.", "Англ. SDU Life"),
    ("Арт клаб", "Организации", "Студенческое творческое сообщество.", "Англ. Art club"),
    ("Мюзик клаб", "Организации", "Музыкальный студенческий клуб.", "Англ. Music club"),
    ("Кантин (Canteen)", "Локации", "Университетская столовая.", "Англ. Canteen"),
    ("Жата / Дорм", "Локации", "Студенческое общежитие.", "Каз. жатақхана / Англ. Dorm"),
    ("Бочка", "Локации", "Специфическая аудитория цилиндрической формы внутри здания SDU.", "Локальный сленг"),
    ("Урбо (Urban)", "Локации", "Популярная кофейня на территории университета.", "Имя собственное"),
    ("Турникет", "Локации", "Пропускная электронная система на входе в университет.", "Общий термин"),
    ("Кофте / Күфте", "Еда и быт", "Фирменные турецкие тефтели, подаваемые в столовой.", "Тур. köfte"),
    ("Кофте тост", "Еда и быт", "Популярный сэндвич с тефтелями из кантина.", "Тур. köfte + toast"),
    ("Шай ішейік / Чай тайм", "Еда и быт", "Призыв сделать перерыв на чай и общение.", "Каз./Англ. гибрид"),
    ("Степа / Степк", "Еда и быт", "Студенческая стипендия.", "Рус. сокращение"),
    ("Айдишка", "Еда и быт", "Электронное студенческое удостоверение (ID-карта).", "Англ. ID + суффикс"),
    ("Cooked", "Общий сленг", "Состояние провала на экзамене («я спекся»).", "Англ. cooked"),
    ("Ngl", "Общий сленг", "Сокращение от «not gonna lie» (не буду врать).", "Англ. акроним"),
    ("ASAP", "Общий сленг", "Сокращение от «as soon as possible» (максимально быстро).", "Англ. акроним"),
    ("Istg", "Общий сленг", "Сокращение от «I swear to god» (клянусь богом).", "Англ. акроним"),
    ("Event", "Общий сленг", "Любое организованное студенческое мероприятие.", "Англ. event"),
    ("Sduдент", "Идентичность", "Самоопределение студента, обучающегося в SDU.", "SDU + студент (гибрид)"),
    ("SDU", "Идентичность", "Неформальная расшифровка: «Самый Дружный Университет».", "Бэкроним")
]

class DatabaseManager:
    @staticmethod
    async def init_db():
        async with aiosqlite.connect(DB_NAME) as db:
            await db.execute('''
                CREATE TABLE IF NOT EXISTS slang_words (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    term TEXT NOT NULL,
                    category TEXT NOT NULL,
                    definition TEXT NOT NULL,
                    origin TEXT NOT NULL
                )
            ''')
            await db.commit()
            
            # Check if empty
            async with db.execute('SELECT COUNT(*) FROM slang_words') as cursor:
                count = await cursor.fetchone()
                if count and count[0] == 0:
                    await DatabaseManager.seed_db(db)

    @staticmethod
    async def seed_db(db: aiosqlite.Connection):
        await db.executemany('''
            INSERT INTO slang_words (term, category, definition, origin)
            VALUES (?, ?, ?, ?)
        ''', INITIAL_DATA)
        await db.commit()

    @staticmethod
    async def get_all_words() -> List[SlangWord]:
        async with aiosqlite.connect(DB_NAME) as db:
            async with db.execute('SELECT id, term, category, definition, origin FROM slang_words ORDER BY id') as cursor:
                rows = await cursor.fetchall()
                return [SlangWord(*row) for row in rows]

    @staticmethod
    async def get_word_by_id(word_id: int) -> Optional[SlangWord]:
        async with aiosqlite.connect(DB_NAME) as db:
            async with db.execute('SELECT id, term, category, definition, origin FROM slang_words WHERE id = ?', (word_id,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return SlangWord(*row)
                return None

    @staticmethod
    async def get_word_paginated(offset: int) -> tuple[Optional[SlangWord], int]:
        """Returns the word at the given offset and the total count of words."""
        async with aiosqlite.connect(DB_NAME) as db:
            async with db.execute('SELECT COUNT(*) FROM slang_words') as cursor:
                count_row = await cursor.fetchone()
                total_count = count_row[0] if count_row else 0
                
            if total_count == 0:
                return None, 0
                
            async with db.execute('SELECT id, term, category, definition, origin FROM slang_words ORDER BY id LIMIT 1 OFFSET ?', (offset,)) as cursor:
                row = await cursor.fetchone()
                if row:
                    return SlangWord(*row), total_count
                return None, total_count

    @staticmethod
    async def get_random_word() -> Optional[SlangWord]:
        async with aiosqlite.connect(DB_NAME) as db:
            async with db.execute('SELECT id, term, category, definition, origin FROM slang_words ORDER BY RANDOM() LIMIT 1') as cursor:
                row = await cursor.fetchone()
                if row:
                    return SlangWord(*row)
                return None
