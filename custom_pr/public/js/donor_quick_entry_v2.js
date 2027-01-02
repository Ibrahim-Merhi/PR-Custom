(() => {
	// Arabic names generally omit short vowels. Keep suggestions editable.
	function suggest(value) {
		const {names, letters} = frappe.boot.pr_name_rules;
		return value.trim().replace(/[ـً-ٰٟ]/g, "").replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي")
			.replace(/[ء-يپڤچگ]+/g, word => {
				if (names[word]) return names[word];
				const latin = Array.from(word, c => letters[c] ?? c).join("");
				return latin.charAt(0).toUpperCase() + latin.slice(1);
			});
	}

	frappe.pr_donor_names = {
		suggest,
		hasArabic: value => /[ء-يپڤچگ]/.test(value || ""),
		fill(doc) {
			const original = (doc.donor_name || "").trim();
			const english = (doc.custom_english_name || "").trim();
			if (!doc.custom_arabic_name) {
				if (this.hasArabic(original)) doc.custom_arabic_name = original;
				else if (this.hasArabic(english)) doc.custom_arabic_name = english;
			}
			if (!english || this.hasArabic(english)) {
				doc.custom_english_name = suggest(english || original || doc.custom_arabic_name || "");
			}
		}
	};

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
			// Save validates get_values() before update_doc(), including on Ctrl+Enter.
			// Restore a cleared suggestion synchronously before mandatory checks.
			const dialog = this.dialog;
			const getValues = dialog.get_values.bind(dialog);
			dialog.get_values = (...args) => {
				const source = (arabic.val() || "").trim();
				const typed = (english.val() || "").trim();
				const value = typed || (manual && lastEdit) || suggest(source);
				if (value) {
					dialog.doc.custom_english_name = value;
					fields.custom_english_name.set_input(value);
				}
				return getValues(...args);
			};
			let lastEdit = english.val();
			let manual = Boolean(lastEdit);
			english.on("input", () => {
				lastEdit = english.val().trim();
				manual = Boolean(lastEdit);
			});
			const update = () => {
				if (manual) return;
				this.dialog.set_value("custom_english_name", suggest(arabic.val()));
			};
			english.on("change blur", () => {
				if (!frappe.pr_donor_names.hasArabic(english.val())) return;
				const value = english.val();
				if (!arabic.val()) this.dialog.set_value("custom_arabic_name", value);
				this.dialog.set_value("custom_english_name", suggest(value));
			});
			arabic.on("input change", update);
			if (this.doc.donor_name) {
				const key = frappe.pr_donor_names.hasArabic(this.doc.donor_name)
					? "custom_arabic_name" : "custom_english_name";
				if (key === "custom_english_name") manual = true;
				if (!this.dialog.get_value(key)) this.dialog.set_value(key, this.doc.donor_name);
			}
			update();
		}

		update_doc() {
			const doc = super.update_doc();
			frappe.pr_donor_names.fill(doc);
			if (doc.__islocal && doc.custom_arabic_name) doc.donor_name = doc.custom_arabic_name.trim();
			return doc;
		}
	};
})();
