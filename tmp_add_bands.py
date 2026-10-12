import sqlite3

conn = sqlite3.connect('db.sqlite3')
cur = conn.cursor()
new_bands = [
    ('Pantera', 'Metal', 1981, 'USA', 'https://upload.wikimedia.org/wikipedia/en/3/3c/Pantera_Vulgar_Display_of_Power.jpg', ''),
    ('Slipknot', 'Metal', 1995, 'USA', 'https://upload.wikimedia.org/wikipedia/en/e/e8/Slipknot_-_Slipknot_cover.jpg', ''),
    ('Opeth', 'Metal', 1990, 'Sweden', 'https://upload.wikimedia.org/wikipedia/en/7/74/Opeth_-_Ghost_Reveries.jpg', ''),
    ('Gojira', 'Metal', 1996, 'France', 'https://upload.wikimedia.org/wikipedia/en/6/68/Gojira_-_Magma.jpg', ''),
    ('Amon Amarth', 'Metal', 1992, 'Sweden', 'https://upload.wikimedia.org/wikipedia/en/8/89/Amon_Amarth_-_Twilight_of_the_Thunder_God.jpg', ''),
    ('Sex Pistols', 'Punk', 1975, 'UK', 'https://upload.wikimedia.org/wikipedia/en/7/79/Sex_Pistols_Never_Mind_the_Bollocks.jpg', ''),
    ('The Clash', 'Punk', 1976, 'UK', 'https://upload.wikimedia.org/wikipedia/en/0/02/TheClash1977.jpg', ''),
    ('Ramones', 'Punk', 1974, 'USA', 'https://upload.wikimedia.org/wikipedia/en/5/5f/Ramones_-_Ramones.jpg', ''),
    ('Dead Kennedys', 'Punk', 1978, 'USA', 'https://upload.wikimedia.org/wikipedia/en/e/e9/DeadKennedysFreshFruitforRottingVegetables.jpg', ''),
    ('Bad Religion', 'Punk', 1980, 'USA', 'https://upload.wikimedia.org/wikipedia/en/f/f5/Bad_Religion_-_Suffer.jpg', ''),
]
for name, genre, year, country, cover, audio in new_bands:
    cur.execute('SELECT id FROM music_genre WHERE name = ?', (genre,))
    genre_row = cur.fetchone()
    if genre_row:
        genre_id = genre_row[0]
    else:
        cur.execute('INSERT INTO music_genre (name) VALUES (?)', (genre,))
        genre_id = cur.lastrowid
    cur.execute('SELECT id FROM music_band WHERE name = ?', (name,))
    if cur.fetchone():
        print('skip existing', name)
        continue
    cur.execute(
        'INSERT INTO music_band (name, genre_id, formed_year, country, image_url, album_cover_url, audio_url, is_archived) VALUES (?, ?, ?, ?, ?, ?, ?, 0)',
        (name, genre_id, year, country, '', cover, audio),
    )
    print('inserted', name)
conn.commit()
conn.close()
print('done')
