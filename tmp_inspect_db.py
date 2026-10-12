import sqlite3
con = sqlite3.connect('db.sqlite3')
cur = con.cursor()
print(cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall())
print('bands', cur.execute('SELECT COUNT(*) FROM music_band').fetchone()[0])
print('genres', cur.execute('SELECT COUNT(*) FROM music_genre').fetchone()[0])
print('people', cur.execute('SELECT COUNT(*) FROM music_person').fetchone()[0])
con.close()
