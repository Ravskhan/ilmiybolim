// django-prose-editor tugmalari va oynalarining o'zbekcha nomlari.
(() => {
  const uz = {
    'paragraph': 'Oddiy matn', 'unordered list': 'Nuqtali roʻyxat', 'ordered list': 'Raqamli roʻyxat',
    'List properties': 'Roʻyxat sozlamalari', 'blockquote': 'Iqtibos', 'horizontal rule': 'Ajratuvchi chiziq',
    'bold': 'Qalin', 'italic': 'Kursiv', 'underline': 'Tagi chizilgan',
    'insert link': 'Havola qoʻyish', 'remove link': 'Havolani olib tashlash',
    'Insert table': 'Jadval qoʻyish', 'Add column': 'Ustun qoʻshish', 'Delete column': 'Ustunni oʻchirish',
    'Add row': 'Qator qoʻshish', 'Delete row': 'Qatorni oʻchirish', 'Merge cells': 'Kataklarni birlashtirish',
    'Split cell': 'Katakni boʻlish', 'Toggle header cell': 'Sarlavha katagi', 'Delete table': 'Jadvalni oʻchirish',
    'undo': 'Ortga qaytarish', 'redo': 'Qayta bajarish',
    'Yes': 'Ha', 'No': 'Yoʻq',     'URL': 'Havola manzili', 'Title': 'Izoh', 'Open in new window': 'Yangi oynada ochish', 'Edit Link': 'Havola',
    'Update': 'Saqlash', 'Insert': 'Qoʻyish', 'Cancel': 'Bekor qilish',
    'Decimal numbers': 'Raqamlar', 'Lowercase letters': 'Kichik harflar', 'Uppercase letters': 'Katta harflar',
    'Lowercase Roman numerals': 'Kichik rim raqamlari', 'Uppercase Roman numerals': 'Katta rim raqamlari',
    'Start at': 'Boshlanish raqami', 'List type': 'Roʻyxat turi', 'Rows': 'Qatorlar', 'Columns': 'Ustunlar',
    'Include header row': 'Sarlavha qatori bilan', 'Table Properties': 'Jadval sozlamalari', 'Insert Table': 'Jadval qoʻyish',
  };
  const previous = window.gettext || ((text) => text);
  window.gettext = (text) => uz[text] || previous(text);

  // Tugma nomlarini kutubxona gettext orqali o'tkazmaydi, shuning uchun ular alohida almashtiriladi.
  const label = () => {
    document.querySelectorAll('.prose-menubar [title]').forEach((el) => {
      if (!uz[el.title]) return;
      el.title = uz[el.title];
      el.setAttribute('aria-label', el.title);
    });
    // Kutubxona "Yes" qiymatini kutadi, shuning uchun faqat ko'rinadigan matn o'zgaradi.
    document.querySelectorAll('dialog option').forEach((el) => {
      if (!uz[el.text]) return;
      el.value = el.value;
      el.text = uz[el.text];
    });
  };
  document.addEventListener('DOMContentLoaded', () => {
    label();
    new MutationObserver(label).observe(document.body, { childList: true, subtree: true });
  });
})();
