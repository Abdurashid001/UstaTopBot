(() => {
  const tg = window.Telegram ? window.Telegram.WebApp : null;
  if (tg) {
    tg.ready();
    tg.expand();
  }

  const UI_TEXT = {
    uz: {
      subtitle: "Ehtiyot qismlar va xizmat narxlari · Zarafshon",
      searchPlaceholder: "Qidirish (SSD, ekran, router...)",
      sortDefault: "Standart tartib",
      sortAsc: "Narx: Arzon → Qimmat",
      sortDesc: "Narx: Qimmat → Arzon",
      onlyInStock: "✅ Faqat mavjudlari",
      loading: "Katalog yuklanmoqda...",
      empty: "So‘rovingiz bo‘yicha tovar topilmadi.",
      currency: "so‘m",
      warranty: "Kafolat",
      months: "oy",
      addToCart: "+ Savatga",
      quickOrder: "Buyurtma",
      cartSelected: "ta tanlandi",
      cartSubmitBtn: "Buyurtma berish",
      cartModalTitle: "Tanlangan tovarlar",
      modalNoteLabel: "Qurilma modeli yoki izoh (ixtiyoriy):",
      modalNotePlaceholder: "Masalan: Lenovo IdeaPad 3, Zarafshon 7 mkr",
      cancel: "Bekor qilish",
      submit: "So‘rov yuborish",
      sending: "Yuborilmoqda...",
      sentToast: "✅ So‘rov ustaga yuborildi! Arizalarim bo‘limida kuzatishingiz mumkin.",
      needTelegramToast: "⚠️ Buyurtma berish uchun Mini App’ni Telegram bot ichida oching.",
      errorToast: "❌ Xatolik yuz berdi. Qayta urinib ko‘ring.",
      adminPartsTab: "🧩 Tovarlar",
      adminTicketsTab: "🎫 Arizalar",
      adminAddBtn: "➕ Tovar qo‘shish",
      adminEditBtn: "✏️ Tahrirlash",
      adminDeleteBtn: "🗑 O‘chirish",
      adminAddTitle: "➕ Yangi tovar qo‘shish",
      adminEditTitle: "✏️ Tovarni tahrirlash",
      adminDeleteConfirm: "Ushbu tovarni katalogdan o‘chirmoqchimisiz?",
      adminSavedToast: "✅ Tovar saqlandi!",
      adminDeletedToast: "🗑 Tovar o‘chirildi!",
      adminTicketUpdatedToast: "✅ Ariza yangilandi!",
      adminUploadDoneToast: "📷 Rasm yuklandi!",
      saveBtn: "Saqlash",
      ticketsOpenBtn: "🆕 Ochiq",
      ticketsAllBtn: "📋 Barchasi",
      noTickets: "Arizalar hozircha yo‘q.",
      manageTicketBtn: "⚙️ Boshqarish",
      stock: {
        in_stock: "Mavjud",
        on_order: "Buyurtma asosida",
        out_of_stock: "Tugagan",
      },
      categories: {
        all: "Barchasi",
        storage: "💾 SSD / HDD",
        ram: "🧠 RAM",
        display: "🖥 Ekranlar",
        power: "🔋 Batareya / БП",
        keyboard: "⌨️ Klaviatura",
        cooling: "❄️ Kuler / Pasta",
        network: "📡 Routerlar",
        printer: "🖨 Printerlar",
        service: "🛠 Xizmatlar",
      },
    },
    ru: {
      subtitle: "Запчасти и цены на ремонт · г. Зарафшан",
      searchPlaceholder: "Поиск запчасти (SSD, матрица, роутер...)",
      sortDefault: "По умолчанию",
      sortAsc: "Цена: Дешевле → Дороже",
      sortDesc: "Цена: Дороже → Дешевле",
      onlyInStock: "✅ Только в наличии",
      loading: "Загрузка каталога...",
      empty: "По вашему запросу товары не найдены.",
      currency: "сум",
      warranty: "Гарантия",
      months: "мес.",
      addToCart: "+ В корзину",
      quickOrder: "Заказать",
      cartSelected: "шт. выбрано",
      cartSubmitBtn: "Оформить запрос",
      cartModalTitle: "Выбранные товары",
      modalNoteLabel: "Модель устройства или комментарий (необязательно):",
      modalNotePlaceholder: "Например: Lenovo IdeaPad 3, Зарафшан 7 мкр",
      cancel: "Отмена",
      submit: "Отправить запрос",
      sending: "Отправка...",
      sentToast: "✅ Запрос отправлен мастеру! Отслеживайте статус в «Моих заявках».",
      needTelegramToast: "⚠️ Откройте Mini App внутри Telegram-бота для отправки заказа.",
      errorToast: "❌ Произошла ошибка. Попробуйте ещё раз.",
      adminPartsTab: "🧩 Товары",
      adminTicketsTab: "🎫 Заявки",
      adminAddBtn: "➕ Добавить",
      adminEditBtn: "✏️ Изменить",
      adminDeleteBtn: "🗑 Удалить",
      adminAddTitle: "➕ Добавить новый товар",
      adminEditTitle: "✏️ Редактировать товар",
      adminDeleteConfirm: "Удалить этот товар из каталога?",
      adminSavedToast: "✅ Товар сохранён!",
      adminDeletedToast: "🗑 Товар удалён!",
      adminTicketUpdatedToast: "✅ Заявка обновлена!",
      adminUploadDoneToast: "📷 Фото загружено!",
      saveBtn: "Сохранить",
      ticketsOpenBtn: "🆕 Открытые",
      ticketsAllBtn: "📋 Все",
      noTickets: "Заявок пока нет.",
      manageTicketBtn: "⚙️ Управлять",
      stock: {
        in_stock: "В наличии",
        on_order: "Под заказ",
        out_of_stock: "Нет в наличии",
      },
      categories: {
        all: "Все",
        storage: "💾 SSD / HDD",
        ram: "🧠 RAM",
        display: "🖥 Матрицы",
        power: "🔋 Батареи / БП",
        keyboard: "⌨️ Клавиатуры",
        cooling: "❄️ Охлаждение",
        network: "📡 Роутеры",
        printer: "🖨 Принтеры",
        service: "🛠 Сервис",
      },
    },
  };

  const CATEGORY_ORDER = [
    "all",
    "storage",
    "ram",
    "display",
    "power",
    "keyboard",
    "cooling",
    "network",
    "printer",
    "service",
  ];

  const params = new URLSearchParams(window.location.search);
  const queryLang = params.get("lang");
  const tgLang = tg?.initDataUnsafe?.user?.language_code;
  let currentLang =
    queryLang === "ru" || queryLang === "uz"
      ? queryLang
      : tgLang === "ru"
      ? "ru"
      : "uz";

  let activeCategory = "all";
  let onlyInStock = false;
  let sortMode = "default";
  let partsCache = [];
  let isAdmin = false;
  let activeAdminTab = "parts";
  let ticketsScope = "open";
  let ticketsCache = [];
  let cart = new Map();
  let orderItems = [];
  let editingPartId = null;
  let editingTicket = null;

  const els = {
    subtitle: document.getElementById("app-subtitle"),
    searchInput: document.getElementById("search-input"),
    sortSelect: document.getElementById("sort-select"),
    btnOnlyStock: document.getElementById("btn-only-stock"),
    categoryTabs: document.getElementById("category-tabs"),
    partsList: document.getElementById("parts-list"),
    catalogView: document.getElementById("catalog-view"),
    adminTicketsView: document.getElementById("admin-tickets-view"),
    adminStatsStrip: document.getElementById("admin-stats-strip"),
    adminTicketsList: document.getElementById("admin-tickets-list"),
    btnTicketsOpen: document.getElementById("btn-tickets-open"),
    btnTicketsAll: document.getElementById("btn-tickets-all"),
    btnLangUz: document.getElementById("btn-lang-uz"),
    btnLangRu: document.getElementById("btn-lang-ru"),
    adminBanner: document.getElementById("admin-banner"),
    tabAdminParts: document.getElementById("tab-admin-parts"),
    tabAdminTickets: document.getElementById("tab-admin-tickets"),
    btnAdminAdd: document.getElementById("btn-admin-add"),
    cartBar: document.getElementById("cart-bar"),
    cartCount: document.getElementById("cart-count"),
    cartTotal: document.getElementById("cart-total"),
    btnOpenCart: document.getElementById("btn-open-cart"),
    modalBackdrop: document.getElementById("modal-backdrop"),
    modalPartName: document.getElementById("modal-part-name"),
    modalPartPrice: document.getElementById("modal-part-price"),
    modalItemsList: document.getElementById("modal-items-list"),
    modalPartDesc: document.getElementById("modal-part-desc"),
    modalNoteLabel: document.getElementById("modal-note-label"),
    modalNote: document.getElementById("modal-note"),
    modalCancel: document.getElementById("modal-cancel"),
    modalSubmit: document.getElementById("modal-submit"),
    adminModalBackdrop: document.getElementById("admin-modal-backdrop"),
    adminModalTitle: document.getElementById("admin-modal-title"),
    adminPartForm: document.getElementById("admin-part-form"),
    admCategory: document.getElementById("adm-category"),
    admNameUz: document.getElementById("adm-name-uz"),
    admNameRu: document.getElementById("adm-name-ru"),
    admDescUz: document.getElementById("adm-desc-uz"),
    admDescRu: document.getElementById("adm-desc-ru"),
    admPrice: document.getElementById("adm-price"),
    admWarranty: document.getElementById("adm-warranty"),
    admStock: document.getElementById("adm-stock"),
    admImageUrl: document.getElementById("adm-image-url"),
    admImageFile: document.getElementById("adm-image-file"),
    admImagePreview: document.getElementById("adm-image-preview"),
    admCancel: document.getElementById("adm-cancel"),
    admSave: document.getElementById("adm-save"),
    ticketModalBackdrop: document.getElementById("ticket-modal-backdrop"),
    adminTicketForm: document.getElementById("admin-ticket-form"),
    tmodTitle: document.getElementById("tmod-title"),
    tmodMeta: document.getElementById("tmod-meta"),
    tmodDesc: document.getElementById("tmod-desc"),
    tmodStatus: document.getElementById("tmod-status"),
    tmodPrice: document.getElementById("tmod-price"),
    tmodReply: document.getElementById("tmod-reply"),
    tmodCancel: document.getElementById("tmod-cancel"),
    tmodSave: document.getElementById("tmod-save"),
    toast: document.getElementById("toast"),
  };

  const NGROK_HDR = { "ngrok-skip-browser-warning": "true" };

  function formatPrice(val) {
    return String(val).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  }

  function partName(part) {
    return currentLang === "ru" ? part.name_ru : part.name_uz || part.name_ru;
  }

  function partDesc(part) {
    return currentLang === "ru"
      ? part.description_ru
      : part.description_uz || part.description_ru;
  }

  function showToast(msg) {
    els.toast.textContent = msg;
    els.toast.classList.remove("hidden");
    setTimeout(() => {
      els.toast.classList.add("hidden");
    }, 3200);
  }

  function applyStaticTranslations() {
    const tr = UI_TEXT[currentLang];
    document.documentElement.lang = currentLang;
    els.subtitle.textContent = tr.subtitle;
    els.searchInput.placeholder = tr.searchPlaceholder;
    els.sortSelect.options[0].text = tr.sortDefault;
    els.sortSelect.options[1].text = tr.sortAsc;
    els.sortSelect.options[2].text = tr.sortDesc;
    els.btnOnlyStock.textContent = tr.onlyInStock;
    els.modalNoteLabel.textContent = tr.modalNoteLabel;
    els.modalNote.placeholder = tr.modalNotePlaceholder;
    els.modalCancel.textContent = tr.cancel;
    els.modalSubmit.textContent = tr.submit;
    els.btnOpenCart.textContent = tr.cartSubmitBtn;
    els.tabAdminParts.textContent = tr.adminPartsTab;
    els.tabAdminTickets.textContent = tr.adminTicketsTab;
    els.btnAdminAdd.textContent = tr.adminAddBtn;
    els.admCancel.textContent = tr.cancel;
    els.admSave.textContent = tr.saveBtn;
    els.btnTicketsOpen.textContent = tr.ticketsOpenBtn;
    els.btnTicketsAll.textContent = tr.ticketsAllBtn;

    els.btnLangUz.classList.toggle("active", currentLang === "uz");
    els.btnLangRu.classList.toggle("active", currentLang === "ru");
  }

  function renderCartBar() {
    if (activeAdminTab === "tickets") {
      els.cartBar.classList.add("hidden");
      return;
    }
    const tr = UI_TEXT[currentLang];
    let totalCount = 0;
    let totalSum = 0;
    cart.forEach((qty, pid) => {
      const part = partsCache.find((p) => p.id === pid);
      if (part) {
        totalCount += qty;
        totalSum += part.price_uzs * qty;
      }
    });
    if (totalCount === 0) {
      els.cartBar.classList.add("hidden");
      return;
    }
    els.cartBar.classList.remove("hidden");
    els.cartCount.textContent = `${totalCount} ${tr.cartSelected}`;
    els.cartTotal.textContent = `${formatPrice(totalSum)} ${tr.currency}`;
  }

  function setCartQty(partId, delta) {
    const next = (cart.get(partId) || 0) + delta;
    if (next <= 0) {
      cart.delete(partId);
    } else {
      cart.set(partId, Math.min(next, 50));
    }
    if (tg?.HapticFeedback) {
      tg.HapticFeedback.selectionChanged();
    }
    renderCartBar();
    renderParts();
  }

  function renderCategoryTabs() {
    const tr = UI_TEXT[currentLang];
    els.categoryTabs.innerHTML = "";
    CATEGORY_ORDER.forEach((cat) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "cat-pill" + (activeCategory === cat ? " active" : "");
      btn.textContent = tr.categories[cat] || cat;
      btn.addEventListener("click", () => {
        activeCategory = cat;
        if (tg?.HapticFeedback) {
          tg.HapticFeedback.selectionChanged();
        }
        renderCategoryTabs();
        renderParts();
      });
      els.categoryTabs.appendChild(btn);
    });
  }

  function renderParts() {
    const tr = UI_TEXT[currentLang];
    const query = els.searchInput.value.trim().toLowerCase();

    let filtered = partsCache.filter((part) => {
      if (activeCategory !== "all" && part.category !== activeCategory) {
        return false;
      }
      if (onlyInStock && part.stock_status !== "in_stock") {
        return false;
      }
      if (!query) return true;
      const haystack = [
        part.name_ru,
        part.name_uz,
        part.description_ru,
        part.description_uz,
      ]
        .join(" ")
        .toLowerCase();
      return haystack.includes(query);
    });

    if (sortMode === "price_asc") {
      filtered = [...filtered].sort((a, b) => a.price_uzs - b.price_uzs);
    } else if (sortMode === "price_desc") {
      filtered = [...filtered].sort((a, b) => b.price_uzs - a.price_uzs);
    }

    els.partsList.innerHTML = "";
    if (filtered.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-state";
      empty.textContent = tr.empty;
      els.partsList.appendChild(empty);
      return;
    }

    filtered.forEach((part) => {
      const card = document.createElement("article");
      card.className = "part-card";

      const header = document.createElement("div");
      header.className = "part-header";

      const catSpan = document.createElement("span");
      catSpan.className = "part-cat";
      catSpan.textContent = tr.categories[part.category] || part.category;

      const stockSpan = document.createElement("span");
      stockSpan.className = `stock-badge stock-${part.stock_status}`;
      stockSpan.textContent = tr.stock[part.stock_status] || part.stock_status;

      header.append(catSpan, stockSpan);

      const mainRow = document.createElement("div");
      mainRow.className = "part-main-row";

      if (part.image_url) {
        const thumb = document.createElement("img");
        thumb.className = "part-thumb";
        thumb.src = part.image_url;
        thumb.alt = partName(part);
        thumb.loading = "lazy";
        mainRow.appendChild(thumb);
      }

      const textCol = document.createElement("div");
      textCol.className = "part-text-col";

      const title = document.createElement("h3");
      title.className = "part-title";
      title.textContent = partName(part);

      const desc = document.createElement("p");
      desc.className = "part-desc";
      desc.textContent = partDesc(part);

      textCol.append(title, desc);
      mainRow.appendChild(textCol);

      const footer = document.createElement("div");
      footer.className = "part-footer";

      const priceBlock = document.createElement("div");
      priceBlock.className = "price-block";

      const priceEl = document.createElement("span");
      priceEl.className = "part-price";
      priceEl.textContent = `${formatPrice(part.price_uzs)} ${tr.currency}`;

      const warrantyEl = document.createElement("span");
      warrantyEl.className = "part-warranty";
      warrantyEl.textContent = `${tr.warranty}: ${part.warranty_months} ${tr.months}`;

      priceBlock.append(priceEl, warrantyEl);

      const actions = document.createElement("div");
      actions.className = "card-actions";

      const qty = cart.get(part.id) || 0;
      if (qty > 0) {
        const qtyBox = document.createElement("div");
        qtyBox.className = "qty-box";
        const minusBtn = document.createElement("button");
        minusBtn.type = "button";
        minusBtn.textContent = "−";
        minusBtn.addEventListener("click", () => setCartQty(part.id, -1));

        const qtyVal = document.createElement("span");
        qtyVal.textContent = String(qty);

        const plusBtn = document.createElement("button");
        plusBtn.type = "button";
        plusBtn.textContent = "+";
        plusBtn.addEventListener("click", () => setCartQty(part.id, 1));

        qtyBox.append(minusBtn, qtyVal, plusBtn);
        actions.appendChild(qtyBox);
      } else {
        const addBtn = document.createElement("button");
        addBtn.type = "button";
        addBtn.className = "btn btn-secondary btn-sm";
        addBtn.textContent = tr.addToCart;
        addBtn.addEventListener("click", () => setCartQty(part.id, 1));
        actions.appendChild(addBtn);
      }

      const orderBtn = document.createElement("button");
      orderBtn.type = "button";
      orderBtn.className = "btn btn-primary btn-sm";
      orderBtn.textContent = tr.quickOrder;
      orderBtn.addEventListener("click", () => openOrderModal([{ part, qty: 1 }]));
      actions.appendChild(orderBtn);

      footer.append(priceBlock, actions);
      card.append(header, mainRow, footer);

      if (isAdmin) {
        const adminRow = document.createElement("div");
        adminRow.className = "admin-card-actions";

        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "btn btn-secondary btn-sm";
        editBtn.textContent = tr.adminEditBtn;
        editBtn.addEventListener("click", () => openAdminModal(part));

        const delBtn = document.createElement("button");
        delBtn.type = "button";
        delBtn.className = "btn btn-danger btn-sm";
        delBtn.textContent = tr.adminDeleteBtn;
        delBtn.addEventListener("click", () => deletePart(part));

        adminRow.append(editBtn, delBtn);
        card.appendChild(adminRow);
      }

      els.partsList.appendChild(card);
    });
  }

  function openOrderModal(items) {
    orderItems = items;
    const tr = UI_TEXT[currentLang];
    const total = items.reduce((sum, it) => sum + it.part.price_uzs * it.qty, 0);

    if (items.length === 1) {
      const item = items[0];
      els.modalPartName.textContent = partName(item.part);
      els.modalPartDesc.textContent = partDesc(item.part);
      els.modalItemsList.classList.add("hidden");
      els.modalItemsList.innerHTML = "";
    } else {
      els.modalPartName.textContent = tr.cartModalTitle;
      els.modalPartDesc.textContent = "";
      els.modalItemsList.innerHTML = "";
      items.forEach((it) => {
        const row = document.createElement("div");
        row.textContent = `• ${it.qty}× ${partName(it.part)} — ${formatPrice(
          it.part.price_uzs * it.qty
        )} ${tr.currency}`;
        els.modalItemsList.appendChild(row);
      });
      els.modalItemsList.classList.remove("hidden");
    }

    els.modalPartPrice.textContent = `${formatPrice(total)} ${tr.currency}`;
    els.modalNote.value = "";
    els.modalBackdrop.classList.remove("hidden");
    els.modalBackdrop.setAttribute("aria-hidden", "false");
  }

  function closeOrderModal() {
    orderItems = [];
    els.modalBackdrop.classList.add("hidden");
    els.modalBackdrop.setAttribute("aria-hidden", "true");
  }

  async function submitInquiry() {
    if (!orderItems.length) return;
    const tr = UI_TEXT[currentLang];
    const initData = tg?.initData || "";
    if (!initData) {
      showToast(tr.needTelegramToast);
      return;
    }

    const wasCartOrder = orderItems.length > 1 || cart.size > 0;
    els.modalSubmit.disabled = true;
    els.modalSubmit.textContent = tr.sending;
    try {
      const res = await fetch("/api/inquiry", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...NGROK_HDR,
        },
        body: JSON.stringify({
          initData,
          items: orderItems.map((it) => ({ part_id: it.part.id, qty: it.qty })),
          note: els.modalNote.value.trim(),
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      if (tg?.HapticFeedback) {
        tg.HapticFeedback.notificationOccurred("success");
      }
      if (wasCartOrder) {
        cart.clear();
        renderCartBar();
        renderParts();
      }
      closeOrderModal();
      showToast(tr.sentToast);
    } catch (_err) {
      if (tg?.HapticFeedback) {
        tg.HapticFeedback.notificationOccurred("error");
      }
      showToast(tr.errorToast);
    } finally {
      els.modalSubmit.disabled = false;
      els.modalSubmit.textContent = tr.submit;
    }
  }

  // ------------------------------------------------------------------
  // Admin Part CRUD & Image Upload
  // ------------------------------------------------------------------
  function updateImagePreview(url) {
    if (url) {
      els.admImagePreview.src = url;
      els.admImagePreview.classList.remove("hidden");
    } else {
      els.admImagePreview.src = "";
      els.admImagePreview.classList.add("hidden");
    }
  }

  function openAdminModal(part = null) {
    const tr = UI_TEXT[currentLang];
    editingPartId = part ? part.id : null;
    els.adminModalTitle.textContent = part ? tr.adminEditTitle : tr.adminAddTitle;

    els.admCategory.value = part ? part.category : "storage";
    els.admNameUz.value = part ? part.name_uz || "" : "";
    els.admNameRu.value = part ? part.name_ru || "" : "";
    els.admDescUz.value = part ? part.description_uz || "" : "";
    els.admDescRu.value = part ? part.description_ru || "" : "";
    els.admPrice.value = part ? String(part.price_uzs) : "";
    els.admWarranty.value = part ? String(part.warranty_months) : "6";
    els.admStock.value = part ? part.stock_status : "in_stock";
    els.admImageUrl.value = part ? part.image_url || "" : "";
    els.admImageFile.value = "";
    updateImagePreview(els.admImageUrl.value);

    els.adminModalBackdrop.classList.remove("hidden");
    els.adminModalBackdrop.setAttribute("aria-hidden", "false");
  }

  function closeAdminModal() {
    editingPartId = null;
    els.adminModalBackdrop.classList.add("hidden");
    els.adminModalBackdrop.setAttribute("aria-hidden", "true");
  }

  async function uploadImageFile(file) {
    const tr = UI_TEXT[currentLang];
    const initData = tg?.initData || "";
    if (!initData) {
      showToast(tr.needTelegramToast);
      return;
    }
    const form = new FormData();
    form.append("file", file);

    try {
      const res = await fetch("/api/admin/upload", {
        method: "POST",
        headers: {
          "X-Telegram-Init-Data": initData,
          ...NGROK_HDR,
        },
        body: form,
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      els.admImageUrl.value = data.url;
      updateImagePreview(data.url);
      showToast(tr.adminUploadDoneToast);
    } catch (_err) {
      showToast(tr.errorToast);
    }
  }

  async function saveAdminPart(e) {
    e.preventDefault();
    const tr = UI_TEXT[currentLang];
    const initData = tg?.initData || "";
    if (!initData) {
      showToast(tr.needTelegramToast);
      return;
    }

    const payload = {
      initData,
      category: els.admCategory.value,
      name_uz: els.admNameUz.value.trim(),
      name_ru: els.admNameRu.value.trim(),
      description_uz: els.admDescUz.value.trim(),
      description_ru: els.admDescRu.value.trim(),
      price_uzs: Number(els.admPrice.value),
      warranty_months: Number(els.admWarranty.value || 0),
      stock_status: els.admStock.value,
      image_url: els.admImageUrl.value.trim(),
    };

    const url = editingPartId
      ? `/api/admin/parts/${editingPartId}`
      : "/api/admin/parts";
    const method = editingPartId ? "PUT" : "POST";

    els.admSave.disabled = true;
    try {
      const res = await fetch(url, {
        method,
        headers: {
          "Content-Type": "application/json",
          ...NGROK_HDR,
        },
        body: JSON.stringify(payload),
      });
      if (!res.ok) {
        let detail = "";
        try {
          const errJson = await res.json();
          if (errJson?.error) detail = `: ${errJson.error}`;
        } catch (_e) {
          // ignore
        }
        throw new Error(detail || `HTTP ${res.status}`);
      }
      closeAdminModal();
      showToast(tr.adminSavedToast);
      await loadParts();
    } catch (err) {
      const msg = err?.message && err.message.startsWith(": ")
        ? `❌ ${err.message.slice(2)}`
        : tr.errorToast;
      showToast(msg);
    } finally {
      els.admSave.disabled = false;
    }
  }

  async function deletePart(part) {
    const tr = UI_TEXT[currentLang];
    const confirmed = window.confirm(`${tr.adminDeleteConfirm}\n(${partName(part)})`);
    if (!confirmed) return;

    const initData = tg?.initData || "";
    try {
      const res = await fetch(`/api/admin/parts/${part.id}`, {
        method: "DELETE",
        headers: {
          "Content-Type": "application/json",
          "X-Telegram-Init-Data": initData,
          ...NGROK_HDR,
        },
        body: JSON.stringify({ initData }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      cart.delete(part.id);
      renderCartBar();
      showToast(tr.adminDeletedToast);
      await loadParts();
    } catch (_err) {
      showToast(tr.errorToast);
    }
  }

  // ------------------------------------------------------------------
  // Admin Tickets Management inside Mini App
  // ------------------------------------------------------------------
  function switchAdminTab(tab) {
    activeAdminTab = tab;
    els.tabAdminParts.classList.toggle("active", tab === "parts");
    els.tabAdminTickets.classList.toggle("active", tab === "tickets");
    els.catalogView.classList.toggle("hidden", tab !== "parts");
    els.adminTicketsView.classList.toggle("hidden", tab !== "tickets");
    els.btnAdminAdd.classList.toggle("hidden", tab !== "parts");
    renderCartBar();
    if (tab === "tickets") {
      loadAdminTickets();
    }
  }

  async function loadAdminTickets() {
    const initData = tg?.initData || "";
    if (!initData) return;
    try {
      const res = await fetch(`/api/admin/tickets?scope=${ticketsScope}`, {
        headers: {
          "X-Telegram-Init-Data": initData,
          ...NGROK_HDR,
        },
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      ticketsCache = Array.isArray(data.tickets) ? data.tickets : [];
      renderAdminStats(data.stats || {});
      renderAdminTickets();
    } catch (_err) {
      showToast(UI_TEXT[currentLang].errorToast);
    }
  }

  function renderAdminStats(stats) {
    els.adminStatsStrip.innerHTML = "";
    const cards = [
      { label: "Ochiq / Открытые", val: String(stats.tickets_open ?? 0) },
      {
        label: "Baho / Рейтинг",
        val: stats.rated_count ? `${stats.avg_rating}⭐ (${stats.rated_count})` : "—",
      },
      {
        label: "Tushum / Выручка",
        val: `${formatPrice(stats.revenue_total_uzs ?? 0)}`,
      },
    ];
    cards.forEach((c) => {
      const div = document.createElement("div");
      div.className = "stat-card";
      const sp = document.createElement("span");
      sp.textContent = c.label;
      const st = document.createElement("strong");
      st.textContent = c.val;
      div.append(sp, st);
      els.adminStatsStrip.appendChild(div);
    });
  }

  function renderAdminTickets() {
    const tr = UI_TEXT[currentLang];
    els.adminTicketsList.innerHTML = "";
    if (!ticketsCache.length) {
      const empty = document.createElement("div");
      empty.className = "empty-state";
      empty.textContent = tr.noTickets;
      els.adminTicketsList.appendChild(empty);
      return;
    }

    ticketsCache.forEach((tk) => {
      const card = document.createElement("article");
      card.className = "part-card";

      const hdr = document.createElement("div");
      hdr.className = "part-header";
      const left = document.createElement("span");
      left.className = "part-cat";
      left.textContent = `#${tk.id} · ${tk.full_name} (${tk.phone})`;
      const badge = document.createElement("span");
      badge.className = "stock-badge stock-in_stock";
      badge.textContent = tk.status;
      hdr.append(left, badge);

      const desc = document.createElement("p");
      desc.className = "part-desc";
      desc.textContent = tk.description;

      const ftr = document.createElement("div");
      ftr.className = "part-footer";
      const meta = document.createElement("span");
      meta.className = "part-warranty";
      const pricePart = tk.final_price_uzs
        ? ` · 💰 ${formatPrice(tk.final_price_uzs)} so‘m`
        : "";
      const ratePart = tk.rating ? ` · ${tk.rating}⭐` : "";
      meta.textContent = `📍 ${tk.address}${pricePart}${ratePart}`;

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "btn btn-primary btn-sm";
      btn.textContent = tr.manageTicketBtn;
      btn.addEventListener("click", () => openTicketModal(tk));

      ftr.append(meta, btn);
      card.append(hdr, desc, ftr);
      els.adminTicketsList.appendChild(card);
    });
  }

  function openTicketModal(tk) {
    editingTicket = tk;
    els.tmodTitle.textContent = `Ariza #${tk.id} · ${tk.full_name}`;
    els.tmodMeta.textContent = `📞 ${tk.phone} · 📍 ${tk.address}`;
    els.tmodDesc.textContent = tk.description;
    els.tmodStatus.value = tk.status;
    els.tmodPrice.value = tk.final_price_uzs ? String(tk.final_price_uzs) : "";
    els.tmodReply.value = "";
    els.ticketModalBackdrop.classList.remove("hidden");
    els.ticketModalBackdrop.setAttribute("aria-hidden", "false");
  }

  function closeTicketModal() {
    editingTicket = null;
    els.ticketModalBackdrop.classList.add("hidden");
    els.ticketModalBackdrop.setAttribute("aria-hidden", "true");
  }

  async function saveAdminTicket(e) {
    e.preventDefault();
    if (!editingTicket) return;
    const initData = tg?.initData || "";
    const tr = UI_TEXT[currentLang];
    els.tmodSave.disabled = true;
    try {
      const res = await fetch(`/api/admin/tickets/${editingTicket.id}/update`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...NGROK_HDR,
        },
        body: JSON.stringify({
          initData,
          status: els.tmodStatus.value,
          final_price_uzs: els.tmodPrice.value ? Number(els.tmodPrice.value) : null,
          reply_text: els.tmodReply.value.trim(),
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      closeTicketModal();
      showToast(tr.adminTicketUpdatedToast);
      await loadAdminTickets();
    } catch (_err) {
      showToast(tr.errorToast);
    } finally {
      els.tmodSave.disabled = false;
    }
  }

  async function checkAdmin() {
    const initData = tg?.initData || "";
    if (!initData) return;
    try {
      const res = await fetch("/api/auth", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...NGROK_HDR,
        },
        body: JSON.stringify({ initData }),
      });
      if (!res.ok) return;
      const data = await res.json();
      if (data.is_admin) {
        isAdmin = true;
        els.adminBanner.classList.remove("hidden");
        renderParts();
      }
    } catch (_err) {
      // ignore
    }
  }

  async function loadParts() {
    try {
      const res = await fetch("/api/parts", { headers: NGROK_HDR });
      const data = await res.json();
      partsCache = Array.isArray(data.parts) ? data.parts : [];
      renderCartBar();
      renderParts();
    } catch (_err) {
      els.partsList.innerHTML = "";
      const errDiv = document.createElement("div");
      errDiv.className = "empty-state";
      errDiv.textContent = UI_TEXT[currentLang].errorToast;
      els.partsList.appendChild(errDiv);
    }
  }

  els.btnLangUz.addEventListener("click", () => {
    currentLang = "uz";
    applyStaticTranslations();
    renderCategoryTabs();
    renderCartBar();
    renderParts();
  });

  els.btnLangRu.addEventListener("click", () => {
    currentLang = "ru";
    applyStaticTranslations();
    renderCategoryTabs();
    renderCartBar();
    renderParts();
  });

  els.searchInput.addEventListener("input", renderParts);
  els.sortSelect.addEventListener("change", () => {
    sortMode = els.sortSelect.value;
    renderParts();
  });
  els.btnOnlyStock.addEventListener("click", () => {
    onlyInStock = !onlyInStock;
    els.btnOnlyStock.classList.toggle("active", onlyInStock);
    renderParts();
  });

  els.btnOpenCart.addEventListener("click", () => {
    const items = [];
    cart.forEach((qty, pid) => {
      const part = partsCache.find((p) => p.id === pid);
      if (part) items.push({ part, qty });
    });
    if (items.length) openOrderModal(items);
  });

  els.modalCancel.addEventListener("click", closeOrderModal);
  els.modalBackdrop.addEventListener("click", (e) => {
    if (e.target === els.modalBackdrop) closeOrderModal();
  });
  els.modalSubmit.addEventListener("click", submitInquiry);

  els.tabAdminParts.addEventListener("click", () => switchAdminTab("parts"));
  els.tabAdminTickets.addEventListener("click", () => switchAdminTab("tickets"));
  els.btnTicketsOpen.addEventListener("click", () => {
    ticketsScope = "open";
    els.btnTicketsOpen.classList.add("active");
    els.btnTicketsAll.classList.remove("active");
    loadAdminTickets();
  });
  els.btnTicketsAll.addEventListener("click", () => {
    ticketsScope = "all";
    els.btnTicketsAll.classList.add("active");
    els.btnTicketsOpen.classList.remove("active");
    loadAdminTickets();
  });

  els.btnAdminAdd.addEventListener("click", () => openAdminModal(null));
  els.admCancel.addEventListener("click", closeAdminModal);
  els.adminModalBackdrop.addEventListener("click", (e) => {
    if (e.target === els.adminModalBackdrop) closeAdminModal();
  });
  els.admImageUrl.addEventListener("input", () => {
    updateImagePreview(els.admImageUrl.value.trim());
  });
  els.admImageFile.addEventListener("change", () => {
    const file = els.admImageFile.files?.[0];
    if (file) uploadImageFile(file);
  });
  els.adminPartForm.addEventListener("submit", saveAdminPart);

  els.tmodCancel.addEventListener("click", closeTicketModal);
  els.ticketModalBackdrop.addEventListener("click", (e) => {
    if (e.target === els.ticketModalBackdrop) closeTicketModal();
  });
  els.adminTicketForm.addEventListener("submit", saveAdminTicket);

  applyStaticTranslations();
  renderCategoryTabs();
  loadParts();
  checkAdmin();
})();
