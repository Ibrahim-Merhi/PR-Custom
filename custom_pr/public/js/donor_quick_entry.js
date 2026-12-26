(() => {
	// Arabic names generally omit short vowels. Keep suggestions editable.
	const names = {
		محمد: "Mohammad", محمود: "Mahmoud", احمد: "Ahmad", ابراهيم: "Ibrahim",
		علي: "Ali", حسن: "Hassan", حسين: "Hussein", خالد: "Khaled", عمر: "Omar",
		يوسف: "Youssef", عبدالله: "Abdullah", عبد: "Abdel", الله: "Allah",
		الرحمن: "Rahman", عبدالعزيز: "Abdulaziz", عبدالسلام: "Abdulsalam",
		عبدالرحمن: "Abdulrahman", خليل: "Khalil", سعيد: "Saeed", طارق: "Tarek",
		مصطفي: "Mustafa", اسماعيل: "Ismail", كريم: "Karim", سامي: "Sami",
		سليم: "Salim", ناصر: "Nasser", فادي: "Fadi", مرعي: "Merhi",
		فاطمة: "Fatima", مريم: "Mariam", سارة: "Sara", ليلي: "Layla",
		لينا: "Lina", نور: "Nour", زينب: "Zainab", هبة: "Hiba", امل: "Amal",
		رنا: "Rana", هدي: "Huda", عائشة: "Aisha", خديجة: "Khadija",
	};
	const letters = {
		ا:"a", ب:"b", ت:"t", ث:"th", ج:"j", ح:"h", خ:"kh", د:"d", ذ:"dh", ر:"r",
		ز:"z", س:"s", ش:"sh", ص:"s", ض:"d", ط:"t", ظ:"z", ع:"a", غ:"gh",
		ف:"f", ق:"q", ك:"k", ل:"l", م:"m", ن:"n", ه:"h", و:"ou", ي:"i",
		ة:"a", ء:"'", ئ:"i", ؤ:"u", پ:"p", ڤ:"v", چ:"ch", گ:"g",
	};
	function suggest(value) {
		return value.trim().replace(/[ـً-ٰٟ]/g, "").replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي")
			.replace(/[ء-يپڤچگ]+/g, word => {
				if (names[word]) return names[word];
				const latin = Array.from(word, c => letters[c] ?? c).join("");
				return latin.charAt(0).toUpperCase() + latin.slice(1);
			});
	}

	frappe.ui.form.DonorQuickEntryForm = class extends frappe.ui.form.QuickEntryForm {
		is_quick_entry() {
			if (!this.doc.__islocal) return super.is_quick_entry();
			const field = key => ({...frappe.meta.get_docfield("Donor", key), reqd: 1});
			const column = () => ({fieldtype: "Column Break"});
			const keys = ["custom_arabic_name", "custom_english_name", "donor_type",
				"custom_state", "custom_phone_numper", "professional_title"];
			const extra = this.mandatory.filter(df => df.reqd && df.fieldname !== "donor_name"
				&& !keys.includes(df.fieldname));
			this.mandatory = [
				field("custom_arabic_name"), column(),
				{...field("custom_english_name"), description: __("Check the suggested English spelling.")},
				{fieldtype: "Section Break", label: __("Information")},
				field("donor_type"), field("custom_state"), column(),
				field("custom_phone_numper"), field("professional_title"), ...extra
			];
			this.skip_redirect_on_error = true;
			return true;
		}

		render_dialog() {
			super.render_dialog();
			const fields = this.dialog.fields_dict;
			if (!fields.custom_arabic_name || !fields.custom_english_name) return;
			for (const df of this.mandatory) {
				if (df.fieldname && df.reqd) this.dialog.set_df_property(df.fieldname, "reqd", 1);
			}
			const arabic = fields.custom_arabic_name.$input;
			const english = fields.custom_english_name.$input;
			let last = "";
			const update = () => {
				if (english.val() && english.val() !== last) return;
				last = suggest(arabic.val());
				english.val(last);
			};
			arabic.on("input change", update);
			if (!arabic.val() && this.doc.donor_name) arabic.val(this.doc.donor_name);
			update();
		}

		update_doc() {
			const doc = super.update_doc();
			if (doc.__islocal && doc.custom_arabic_name) doc.donor_name = doc.custom_arabic_name.trim();
			return doc;
		}
	};
})();
