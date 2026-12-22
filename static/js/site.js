(() => {
  const burger = document.querySelector('.burger');
  const nav = document.getElementById('menyu');
  const subs = [...document.querySelectorAll('.has-sub > button')];
  const closeSubs = (except) => subs.forEach((b) => b !== except && b.setAttribute('aria-expanded', 'false'));

  burger.addEventListener('click', () => {
    const open = burger.getAttribute('aria-expanded') !== 'true';
    burger.setAttribute('aria-expanded', open);
    nav.classList.toggle('open', open);
  });
  subs.forEach((b) => b.addEventListener('click', () => {
    closeSubs(b);
    b.setAttribute('aria-expanded', b.getAttribute('aria-expanded') !== 'true');
  }));
  document.addEventListener('click', (e) => { if (!e.target.closest('.has-sub')) closeSubs(); });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    const open = subs.find((b) => b.getAttribute('aria-expanded') === 'true');
    if (open) { closeSubs(); open.focus(); }
    else if (nav.classList.contains('open')) { burger.click(); burger.focus(); }
  });
})();

// Iqtibosni nusxalash
document.querySelectorAll('[data-copy]').forEach((button) => {
  button.addEventListener('click', async () => {
    const source = document.getElementById(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(source.textContent.trim());
      const label = button.textContent;
      button.textContent = button.dataset.done;
      button.parentElement.querySelector('[role="status"]').textContent = button.dataset.done;
      setTimeout(() => { button.textContent = label; }, 2000);
    } catch {
      // HTTPS bo'lmasa brauzer ruxsat bermaydi: matn belgilanadi, foydalanuvchi o'zi nusxalaydi.
      getSelection().selectAllChildren(source);
    }
  });
});

// Suratlarni kattalashtirish. JavaScript bo'lmasa, havola surat sahifasini ochadi.
document.querySelectorAll('[data-lightbox]').forEach((list) => {
  const links = [...list.querySelectorAll('a')];
  const box = document.querySelector('dialog.box');
  let index = 0;
  const show = (i) => {
    index = (i + links.length) % links.length;
    const caption = links[index].querySelector('span')?.textContent || '';
    box.querySelector('img').src = links[index].dataset.full;
    box.querySelector('img').alt = caption;
    box.querySelector('figcaption').textContent = caption;
  };
  links.forEach((link, i) => link.addEventListener('click', (e) => {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;
    e.preventDefault();
    show(i);
    box.showModal();
  }));
  box.addEventListener('click', (e) => {
    if (e.target === box || 'close' in e.target.dataset) box.close();
    else if (e.target.dataset.step) show(index + Number(e.target.dataset.step));
  });
  box.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft') show(index - 1);
    if (e.key === 'ArrowRight') show(index + 1);
  });
});

// Telefonda filtr yig'ilgan holda turadi, natijalar darhol ko'rinadi.
if (matchMedia('(max-width: 56rem)').matches) {
  document.querySelectorAll('[data-narrow-close]').forEach((d) => { d.open = false; });
}

// Kabinet: fayl tanlanganda darhol tekshirish va suratni oldindan ko'rsatish.
// Bu faqat qulaylik uchun, asosiy tekshiruv serverda.
document.querySelectorAll('input[type="file"][data-max-mb]').forEach((input) => {
  input.addEventListener('change', () => {
    input.parentElement.querySelectorAll('.preview, .file-error').forEach((el) => el.remove());
    const file = input.files[0];
    if (!file) return;
    const allowed = input.accept.split(',').some((ext) => file.name.toLowerCase().endsWith(ext));
    const limit = Number(input.dataset.maxMb);
    let problem = '';
    if (!allowed) problem = `Bu fayl turi mos emas. Kerakli tur: ${input.accept.replaceAll('.', '').replaceAll(',', ', ')}.`;
    else if (file.size > limit * 1024 * 1024) problem = `Fayl juda katta. Eng koʻpi ${limit} MB.`;
    if (problem) {
      const p = document.createElement('p');
      p.className = 'file-error';
      p.setAttribute('role', 'alert');
      p.textContent = problem;
      input.value = '';
      input.after(p);
    } else if (!file.name.toLowerCase().endsWith('.pdf')) {
      const reader = new FileReader();
      reader.onload = () => {
        const img = new Image();
        img.className = 'preview';
        img.alt = 'Tanlangan surat';
        img.src = reader.result;
        input.after(img);
      };
      reader.readAsDataURL(file);
    }
  });
});

// Ikki marta bosilsa, yozuv ikki marta qo'shilmasin.
document.querySelectorAll('form[data-once]').forEach((form) => {
  form.addEventListener('submit', () => {
    const button = form.querySelector('[type="submit"]');
    setTimeout(() => { button.disabled = true; button.textContent = 'Yuborilmoqda...'; });
  });
});
addEventListener('pageshow', (e) => { if (e.persisted && document.querySelector('form[data-once]')) location.reload(); });
