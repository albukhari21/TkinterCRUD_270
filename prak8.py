import sqlite3
import tkinter as tk
from tkinter import messagebox
from pathlib import Path


DB_FILENAME = Path(__file__).with_suffix('.db')


def init_db(db_path: Path = DB_FILENAME):
	"""Create database and table `nilai_siswa` if not exists."""
	conn = sqlite3.connect(db_path)
	cur = conn.cursor()
	cur.execute(
		"""
		CREATE TABLE IF NOT EXISTS nilai_siswa (
			id INTEGER PRIMARY KEY AUTOINCREMENT,
			nama_siswa TEXT NOT NULL,
			biologi REAL NOT NULL,
			fisika REAL NOT NULL,
			inggris REAL NOT NULL,
			prediksi_fakultas TEXT NOT NULL,
			created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
		)
		"""
	)
	conn.commit()
	conn.close()


def predict_fakultas(biologi: float, fisika: float, inggris: float) -> str:
	"""Predict fakultas based on highest subject score.

	Rules (from user):
	- If Biologi is highest -> Kedokteran
	- If Fisika is highest -> Teknik
	- If Inggris is highest -> Bahasa

	Tie handling (assumption): if two or more scores are equal and highest,
	break ties with priority: Biologi > Fisika > Inggris.
	"""
	# Build list of (score, subject) and pick max with subject priority
	# We invert priority into the order of the list when equal.
	scores = {
		'Biologi': biologi,
		'Fisika': fisika,
		'Inggris': inggris,
	}

	# Determine maximum score value
	max_score = max(scores.values())

	# Subjects that have the max score, in priority order
	priority = ['Biologi', 'Fisika', 'Inggris']
	for subj in priority:
		if scores[subj] == max_score:
			if subj == 'Biologi':
				return 'Kedokteran'
			if subj == 'Fisika':
				return 'Teknik'
			if subj == 'Inggris':
				return 'Bahasa'

	# Fallback (shouldn't reach)
	return 'Tidak diketahui'


class App:
	def __init__(self, root: tk.Tk):
		self.root = root
		root.title('Prediksi Fakultas (Tkinter + SQLite)')

		# Labels and entries
		tk.Label(root, text='Nama Siswa:').grid(row=0, column=0, sticky='e', padx=6, pady=6)
		self.entry_nama = tk.Entry(root, width=30)
		self.entry_nama.grid(row=0, column=1, padx=6, pady=6)

		tk.Label(root, text='Biologi:').grid(row=1, column=0, sticky='e', padx=6, pady=6)
		self.entry_bio = tk.Entry(root, width=10)
		self.entry_bio.grid(row=1, column=1, sticky='w', padx=6, pady=6)

		tk.Label(root, text='Fisika:').grid(row=2, column=0, sticky='e', padx=6, pady=6)
		self.entry_fis = tk.Entry(root, width=10)
		self.entry_fis.grid(row=2, column=1, sticky='w', padx=6, pady=6)

		tk.Label(root, text='Inggris:').grid(row=3, column=0, sticky='e', padx=6, pady=6)
		self.entry_ing = tk.Entry(root, width=10)
		self.entry_ing.grid(row=3, column=1, sticky='w', padx=6, pady=6)

		# Submit button
		btn = tk.Button(root, text='Submit', command=self.on_submit, width=12)
		btn.grid(row=4, column=0, columnspan=2, pady=10)

	def on_submit(self):
		nama = self.entry_nama.get().strip()
		bio = self.entry_bio.get().strip()
		fis = self.entry_fis.get().strip()
		ing = self.entry_ing.get().strip()

		if not nama:
			messagebox.showerror('Error', 'Nama siswa harus diisi.')
			return

		# Validate numeric scores
		try:
			bio_v = float(bio)
			fis_v = float(fis)
			ing_v = float(ing)
		except ValueError:
			messagebox.showerror('Error', 'Nilai harus berupa angka (contoh: 75 atau 88.5).')
			return

		# Optional: enforce 0-100 range
		for val, label in ((bio_v, 'Biologi'), (fis_v, 'Fisika'), (ing_v, 'Inggris')):
			if val < 0 or val > 100:
				messagebox.showerror('Error', f'Nilai {label} harus antara 0 dan 100.')
				return

		prediksi = predict_fakultas(bio_v, fis_v, ing_v)

		# Save to DB
		try:
			conn = sqlite3.connect(DB_FILENAME)
			cur = conn.cursor()
			cur.execute(
				"INSERT INTO nilai_siswa (nama_siswa, biologi, fisika, inggris, prediksi_fakultas) VALUES (?, ?, ?, ?, ?)",
				(nama, bio_v, fis_v, ing_v, prediksi),
			)
			conn.commit()
			conn.close()
		except Exception as e:
			messagebox.showerror('Database Error', f'Gagal menyimpan data: {e}')
			return

		messagebox.showinfo('Sukses', f'Prediksi: {prediksi}\nData berhasil disimpan ke database.')

		# Clear entries for next input
		self.entry_nama.delete(0, tk.END)
		self.entry_bio.delete(0, tk.END)
		self.entry_fis.delete(0, tk.END)
		self.entry_ing.delete(0, tk.END)


def main():
	init_db()
	root = tk.Tk()
	app = App(root)
	root.mainloop()


if __name__ == '__main__':
	main()

