# products.py - дані про товари (квіти) для магазину

products = {
    # Тюльпани
    1: {
        "name": "Букет білих тюльпанів 'Перлина'",
        "price": 2450,
        "description": "На фото букетіз 35 білого тюльпана",
        "image": "tulip_perluna.jpg",
        "category": "тюльпани",
        "available": True
    },
    2: {
        "name": "Букет тюльпанів 'Контраст весни'",
        "price": 1500,
        "description": "25 яскраво-жовтих тюльпанів",
        "image": "tulip_yellow.jpg",
        "category": "тюльпани",
        "available": True
    },
    3: {
        "name": "Букет 'Перлина любові'",
        "price": 1000,
        "description": "20 білих тюльпанів",
        "image": "tulip_white.jpg",
        "category": "тюльпани",
        "available": True
    },
    
    # Гортензії
    4: {
        "name": "Букет 'Сапфір'",
        "price": 4800,
        "description": "Композиція знаходиться у оксамитовій коробції. Складається з: гортензії, фрезії, евкаліпту синерея",
        "image": "hydrangea_blue.jpg",
        "category": "гортензії",
        "available": True
    },
    5: {
        "name": "Букет 'Рожевий ранок'",
        "price": 9100,
        "description": "До складу букета входить півонії, троянда спрей Місті Бабблз, гортензія, евкаліпт",
        "image": "hydrangea_pink.jpg",
        "category": "гортензії",
        "available": True
    },
    6: {
        "name": "Букет із гортензій",
        "price": 3200,
        "description": "До складу букета входить 5 гортензій різних кольорів. Букет оформлений у двокольорову дизайнерську обгортку і прикрашений атласним бантом.",
        "image": "hydrangea_purple.jpg",
        "category": "гортензії",
        "available": True
    },
    
    # Півонії
    7: {
        "name": "Букет із троянд і півоній 'НБарбі'",
        "price": 11950,
        "description": "Ніжний букет з ароматними імпортними трояндами Вайт Охара, піоноподібними трояндами спрей Місті Бабблз, голландськими півоніями та евкаліптом",
        "image": "peony_barbi.jpg",
        "category": "півонії",
        "available": True
    },
    8: {
        "name": "Букет 'Білосніжка'",
        "price": 3355,
        "description": "9 білих півоній",
        "image": "peony_white.jpg",
        "category": "півонії",
        "available": True
    },
    9: {
        "name": "Букет із 25 голландських піонів",
        "price": 9080,
        "description": "Голландські піони славляться своєю величністю та насиченим кольором. Кожен бутон – це окремий шедевр природи",
        "image": "peony_gol.jpg",
        "category": "півонії",
        "available": True
    },
    
    # Еустоми
    10: {
        "name": "Букет 'Лавандовий туман'",
        "price": 1250,
        "description": "Букет фіолетових еустом 7 шт",
        "image": "eustoma_lavender.jpg",
        "category": "еустоми",
        "available": True
    },
    11: {
        "name": "Кошик рожевих та білих еустом",
        "price": 5200,
        "description": "Різнокольорові еустоми в кошику",
        "image": "eustoma_kosh.jpg",
        "category": "еустоми",
        "available": True
    },
    12: {
        "name": "Букет 'Біла симфонія'",
        "price": 2550,
        "description": "Букет з ніжних еустом у класичній упаковці",
        "image": "eustoma_white.jpg",
        "category": "еустоми",
        "available": True
    },
    
    # Сезонні
    13: {
        "name": "Букет-комплімент 'Фрезія'",
        "price": 3750,
        "description": "Букет-комплімент з фрезвєю та хелеборусом, оформлений у дизайнерське пакування",
        "image": "season_fresia.jpg",
        "category": "сезонні",
        "available": True
    },
    14: {
        "name": "Букет з бузку",
        "price": 800,
        "description": "Композиція з рузнокольоровго бузку",
        "image": "season_buzok.jpg",
        "category": "сезонні",
        "available": True
    },
    15: {
        "name": "Букет з гвоздик",
        "price": 850,
        "description": "Букет складається з 49 гвоздик",
        "image": "season_gwozd.jpg",
        "category": "сезонні",
        "available": True
    },

    # Троянди поштучно
    16: {
        "name": "Червона троянда",
        "price": 70,
        "description": "Червона троянда преміум якості, довжина стебла 80 см",
        "image": "rose_red.jpg",
        "category": "троянди",
        "available": True,
        "unit": "шт"
    },
    17: {
        "name": "Біла троянда",
        "price": 75,
        "description": "Українська однобутонна троянда білого кольору, довжина стебла 60 см",
        "image": "rose_white.jpg",
        "category": "троянди",
        "available": True,
        "unit": "шт"
    },
    18: {
        "name": "Рожева троянда",
        "price": 80,
        "description": "Ніжно-рожева троянда, довжина стебла 55 см",
        "image": "rose_pink.jpg",
        "category": "троянди",
        "available": True,
        "unit": "шт"
    },
    19: {
        "name": "Яскраво-рожева троянда",
        "price": 85,
        "description": "Яскраво-рожева троянда, довжина стебла 70 см",
        "image": "rose_werrypink.jpg",
        "category": "троянди",
        "available": True,
        "unit": "шт"
    }
}

categories = {
    "тюльпани": "🌷 Букети тюльпанів",
    "гортензії": "🌸 Букети гортензій",
    "півонії": "🌺 Букети з півоніями",
    "еустоми": "💮 Букети еустом",
    "сезонні": "🍂 Сезонні букети",
    "троянди": "🌹 Троянди поштучно"
}