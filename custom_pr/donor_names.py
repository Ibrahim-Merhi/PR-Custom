import re

# Local spelling suggestions shared with Desk.
NAMES = {
	"محمد": "Mohammad",
	"محمود": "Mahmoud",
	"احمد": "Ahmad",
	"ابراهيم": "Ibrahim",
	"علي": "Ali",
	"حسن": "Hassan",
	"حسين": "Hussein",
	"خالد": "Khaled",
	"عمر": "Omar",
	"يوسف": "Youssef",
	"عبدالله": "Abdullah",
	"عبد": "Abdel",
	"الله": "Allah",
	"الرحمن": "Rahman",
	"عبدالعزيز": "Abdulaziz",
	"عبدالسلام": "Abdulsalam",
	"عبدالرحمن": "Abdulrahman",
	"خليل": "Khalil",
	"سعيد": "Saeed",
	"طارق": "Tarek",
	"مصطفي": "Mustafa",
	"اسماعيل": "Ismail",
	"كريم": "Karim",
	"سامي": "Sami",
	"سليم": "Salim",
	"ناصر": "Nasser",
	"فادي": "Fadi",
	"مرعي": "Merhi",
	"فاطمة": "Fatima",
	"مريم": "Mariam",
	"سارة": "Sara",
	"ليلي": "Layla",
	"لينا": "Lina",
	"نور": "Nour",
	"زينب": "Zainab",
	"هبة": "Hiba",
	"امل": "Amal",
	"رنا": "Rana",
	"هدي": "Huda",
	"عائشة": "Aisha",
	"خديجة": "Khadija"
}
LETTERS = {
	"ا": "a",
	"ب": "b",
	"ت": "t",
	"ث": "th",
	"ج": "j",
	"ح": "h",
	"خ": "kh",
	"د": "d",
	"ذ": "dh",
	"ر": "r",
	"ز": "z",
	"س": "s",
	"ش": "sh",
	"ص": "s",
	"ض": "d",
	"ط": "t",
	"ظ": "z",
	"ع": "a",
	"غ": "gh",
	"ف": "f",
	"ق": "q",
	"ك": "k",
	"ل": "l",
	"م": "m",
	"ن": "n",
	"ه": "h",
	"و": "ou",
	"ي": "i",
	"ة": "a",
	"ء": "'",
	"ئ": "i",
	"ؤ": "u",
	"پ": "p",
	"ڤ": "v",
	"چ": "ch",
	"گ": "g"
}

ARABIC = re.compile("[ء-يپڤچگ]+")


def boot_rules(bootinfo):
	bootinfo.pr_name_rules = {"names": NAMES, "letters": LETTERS}


def suggest(value):
	def spelling(match):
		word = match.group()
		return NAMES.get(word) or "".join(LETTERS.get(c, c) for c in word).capitalize()

	value = re.sub("[ـً-ٰٟ]", "", value.strip())
	return ARABIC.sub(spelling, re.sub("[أإآٱ]", "ا", value).replace("ى", "ي"))


def fill_names(doc, method=None):
	original = (doc.donor_name or "").strip()
	english = (doc.custom_english_name or "").strip()
	if not doc.custom_arabic_name:
		if ARABIC.search(original):
			doc.custom_arabic_name = original
		elif ARABIC.search(english):
			doc.custom_arabic_name = english
	if not english or ARABIC.search(english):
		doc.custom_english_name = suggest(english or original or doc.custom_arabic_name or "")
