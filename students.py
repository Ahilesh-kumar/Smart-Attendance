import sqlite3

DB = "C:/Users/ADMIN/smart_attendance/database/attendance.db"

students = [
    ("AADHARSH A M", "25AM001"),
    ("ADITHYA T", "25AM002"),
    ("AGATHEESWARAN K", "25AM003"),
    ("AHILESH K P", "25AM004"),
    ("AHILESH KUMAR D", "25AM005"),
    ("AJAY A T", "25AM006"),
    ("AKASH T", "25AM007"),
    ("ALISETTY SHRI KARTHICK", "25AM008"),
    ("ANUSRI S", "25AM009"),
    ("ARAVIND S", "25AM010"),
    ("ASHMITHAA R", "25AM011"),
    ("ASHWANTH N", "25AM012"),
    ("ASWINI M", "25AM013"),
    ("ASWITHA A", "25AM014"),
    ("AVANEESH K M", "25AM015"),
    ("BARANI DHARAN R", "25AM016"),
    ("BOOMESWAR D", "25AM017"),
    ("DHAMODHARAN M", "25AM018"),
    ("DHANUSH KUMAR K", "25AM019"),
    ("DHARSHAN R", "25AM020"),
    ("DHARSHINI V", "25AM021"),
    ("DHIVAKAR N K", "25AM022"),
    ("DINESH V", "25AM023"),
    ("FAYZUL WAHIT A", "25AM024"),
    ("GANTHA SWAROOPAN V M", "25AM025"),
    ("GOWTHAM B", "25AM026"),
    ("HANITHA R", "25AM027"),
    ("HARISH T", "25AM028"),
    ("HARISMITA R", "25AM029"),
    ("HARSHINI P", "25AM030"),
    ("HARSHIT NARAYAN G V", "25AM031"),
    ("HEAMANTH K R S", "25AM032"),
    ("ILAVARASAN P", "25AM033"),
    ("INIYA BHARATHI B", "25AM034"),
    ("JAGADEESAN G", "25AM035"),
    ("JAGAN K J", "25AM036"),
    ("JAI GAUTHAM S", "25AM037"),
    ("JAI SHREE P B", "25AM038"),
    ("JAIPRAKASH S", "25AM039"),
    ("JANA PRAVEEN M", "25AM040"),
    ("JAYASHREE B", "25AM041"),
    ("JEEVITHA V", "25AM042"),
    ("KANIKSHA S", "25AM043"),
    ("KANISHKA S", "25AM044"),
    ("KARTHIK ESHWAR S", "25AM045"),
    ("KARTHIK R", "25AM046"),
    ("KAVIN S", "25AM047"),
    ("KAVISH A M", "25AM048"),
    ("KAVISHARMITHA A M", "25AM049"),
    ("KEERTHANADHARSHINI K", "25AM050"),
    ("KEERTHI SHREE V", "25AM051"),
    ("KIRIT L", "25AM052"),
    ("KIRUBANANTHAM M", "25AM053"),
    ("KISHOR S T", "25AM054"),
    ("KISHORE B N", "25AM055"),
    ("KRITHIK BHALA S", "25AM056"),
    ("KRITHIK K B", "25AM057"),
    ("LAKSHANA T", "25AM058"),
    ("LIPINESHKUMAR M", "25AM059"),
    ("LOGESH B", "25AM060"),
    ("LOGESH KUMAR M", "25AM061"),
    ("LUCKSHANA K", "25AM062"),
    ("MAHALAKSHMI R", "25AM063"),
    ("ISABEL ALI", "25AM128"),
    ("MOHHAMAD SAKAR", "25AM130"),
    ("SIDRA ALI", "25AM132"),
    ("SIDRA SOLIMAN", "25AM133"),
]

conn = sqlite3.connect(DB)
cursor = conn.cursor()
added = 0
skipped = 0

for name, roll in students:
    try:
        cursor.execute("INSERT INTO students (name, roll_no) VALUES (?,?)", (name, roll))
        added += 1
    except sqlite3.IntegrityError:
        skipped += 1

conn.commit()
conn.close()
print(f"✅ {added} students added successfully!")
print(f"⚠️ {skipped} already existed, skipped!")
