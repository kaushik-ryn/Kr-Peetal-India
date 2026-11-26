/**
 * KR Peetal INDIA - Interactive E-Commerce Client Scripts
 * Ultra-Smooth Cart & Checkout UX
 */

document.addEventListener('DOMContentLoaded', function () {
  initCartDrawer();
  initMakeItYoursButtons();
  initProductDetailForm();
  initFullCartPageInteractions();
  initLiveSearch();
  initDrawerDelegatedActions();
  syncCartFromServer();
});

// Toast notification helper
function showToast(message) {
  let toast = document.getElementById('toast-notice');
  if (!toast) {
    toast = document.createElement('div');
    toast.id = 'toast-notice';
    toast.className = 'toast-notice';
    document.body.appendChild(toast);
  }
  toast.innerHTML = `<span style="color: #DEB150; font-size: 16px;">✦</span> <span>${message}</span>`;
  toast.classList.add('show');
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => {
    toast.classList.remove('show');
  }, 3000);
}

// Get CSRF Token from cookie or DOM
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue || document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
}

// Open / Close Cart Drawer
function openCartDrawer() {
  const drawer = document.getElementById('cart-drawer');
  const overlay = document.querySelector('.cart-drawer-overlay');
  if (drawer && overlay) {
    drawer.classList.add('active');
    overlay.classList.add('active');
    document.body.style.overflow = 'hidden';
    syncCartFromServer();
  }
}

function closeCartDrawer() {
  const drawer = document.getElementById('cart-drawer');
  const overlay = document.querySelector('.cart-drawer-overlay');
  if (drawer && overlay) {
    drawer.classList.remove('active');
    overlay.classList.remove('active');
    document.body.style.overflow = '';
  }
}

function initCartDrawer() {
  const openButtons = document.querySelectorAll('.js-open-cart');
  const overlay = document.querySelector('.cart-drawer-overlay');

  openButtons.forEach(btn => {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      openCartDrawer();
    });
  });

  document.addEventListener('click', function (e) {
    if (e.target.closest('.js-close-cart')) {
      e.preventDefault();
      closeCartDrawer();
    }
  });

  if (overlay) {
    overlay.addEventListener('click', closeCartDrawer);
  }
}

// Sync cart state from server
function syncCartFromServer() {
  fetch('/cart/json/', {
    headers: { 'X-Requested-With': 'XMLHttpRequest' }
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      renderCartDrawer(data);
    }
  })
  .catch(err => console.debug('Sync cart info:', err));
}

// Render Cart Drawer in real time without page reload
function renderCartDrawer(data, newlyAddedId) {
  if (!data) return;

  const count = data.cart_count || 0;
  const subtotal = data.cart_subtotal || '0.00';

  // 1. Update Cart Badges in Header
  document.querySelectorAll('.cart-badge').forEach(badge => {
    badge.textContent = count;
    badge.classList.remove('bounce');
    void badge.offsetWidth; // trigger reflow
    badge.classList.add('bounce');
  });

  // 2. Update Header Count & Subtotals in Drawer
  document.querySelectorAll('.js-drawer-count').forEach(el => {
    el.textContent = `(${count})`;
  });

  document.querySelectorAll('.js-drawer-subtotal').forEach(el => {
    el.textContent = `₹${subtotal}`;
  });

  const listEl = document.getElementById('drawer-items-list') || document.getElementById('cart-drawer-body');
  const footerEl = document.getElementById('cart-drawer-footer');

  if (!listEl) return;

  // 3. Handle Empty State vs Items
  if (!data.items || data.items.length === 0) {
    listEl.innerHTML = `
      <div class="drawer-empty-state" id="drawer-empty-state">
        <div style="font-size: 40px; margin-bottom: 12px;">🪔</div>
        <div class="font-serif" style="font-size: 20px; color: var(--blue-deep); margin-bottom: 6px;">Your sacred bag is empty</div>
        <p style="font-size: 13px; color: var(--text-secondary); margin-bottom: 20px;">Explore authentic handcrafted brassware for your home temple.</p>
        <a href="/shop/" class="btn-primary-gold" style="padding: 10px 24px; font-size: 13px; display: inline-block;">Browse Collection →</a>
      </div>
    `;
    if (footerEl) footerEl.style.display = 'none';
  } else {
    let itemsHtml = '';
    data.items.forEach(item => {
      const isNew = newlyAddedId && (item.id === newlyAddedId || item.product_id === newlyAddedId);
      itemsHtml += `
        <div class="cart-drawer-item ${isNew ? 'item-highlight' : ''}" id="drawer-item-${item.id}">
          <img src="${item.image_url}" alt="${item.name}" class="cart-drawer-item-thumb">
          <div class="cart-drawer-item-details">
            <a href="${item.url}" class="cart-drawer-item-title">${item.name}</a>
            <div style="font-size: 11.5px; color: var(--text-muted); margin-bottom: 4px;">${item.subtitle || ''}</div>
            <div class="cart-drawer-item-price">₹${item.price}</div>
            
            <div style="display: flex; align-items: center; justify-content: space-between; margin-top: 8px;">
              <div class="drawer-qty-stepper">
                <button type="button" class="drawer-qty-btn js-qty-decrease" data-id="${item.id}" aria-label="Decrease quantity">−</button>
                <span class="drawer-qty-val" id="drawer-qty-val-${item.id}">${item.quantity}</span>
                <button type="button" class="drawer-qty-btn js-qty-increase" data-id="${item.id}" aria-label="Increase quantity">+</button>
              </div>
              <button type="button" class="drawer-remove-btn js-qty-remove" data-id="${item.id}" title="Remove from bag">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="3 6 5 6 21 6"></polyline>
                  <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
                </svg>
                <span>Remove</span>
              </button>
            </div>
          </div>
        </div>
      `;
    });

    listEl.innerHTML = itemsHtml;
    if (footerEl) footerEl.style.display = 'block';
  }

  // 4. Also update full /cart/ page if currently on it
  updateFullCartPageDOM(data);
}

// Update quantity or remove item (Instant AJAX)
function updateCartQuantity(itemId, action) {
  const formData = new FormData();
  formData.append('item_id', itemId);
  formData.append('action', action);

  const targetItem = document.getElementById(`drawer-item-${itemId}`);
  if (targetItem) {
    if (action === 'remove') {
      targetItem.style.transition = 'all 0.25s ease';
      targetItem.style.opacity = '0.3';
      targetItem.style.transform = 'translateX(15px)';
    } else if (action === 'increase') {
      const qtyEl = document.getElementById(`drawer-qty-val-${itemId}`);
      if (qtyEl) qtyEl.textContent = parseInt(qtyEl.textContent || '1') + 1;
    } else if (action === 'decrease') {
      const qtyEl = document.getElementById(`drawer-qty-val-${itemId}`);
      const cur = parseInt(qtyEl?.textContent || '1');
      if (cur > 1 && qtyEl) {
        qtyEl.textContent = cur - 1;
      } else {
        targetItem.style.opacity = '0.3';
      }
    }
  }

  fetch('/cart/update/', {
    method: 'POST',
    headers: {
      'X-Requested-With': 'XMLHttpRequest',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: formData
  })
  .then(res => {
    if (!res.ok) throw new Error('Update failed');
    return res.json();
  })
  .then(data => {
    if (data.success) {
      renderCartDrawer(data);
      if (action === 'remove') {
        showToast('Item removed from your bag');
      } else {
        showToast('Sacred bag updated');
      }
    }
  })
  .catch(err => {
    console.error('Error updating cart:', err);
    syncCartFromServer();
  });
}

// Add quick item directly from sidebar
function addQuickItemToCart(productId, btnEl) {
  const originalText = btnEl ? btnEl.innerHTML : '+ Add';
  if (btnEl) {
    btnEl.innerHTML = '...';
    btnEl.disabled = true;
  }

  const formData = new FormData();
  formData.append('product_id', productId);
  formData.append('quantity', '1');

  fetch('/cart/add/', {
    method: 'POST',
    headers: {
      'X-Requested-With': 'XMLHttpRequest',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: formData
  })
  .then(res => res.json())
  .then(data => {
    if (btnEl) {
      btnEl.innerHTML = '✓ Added';
      btnEl.style.backgroundColor = '#15803d';
      btnEl.style.borderColor = '#15803d';
      btnEl.style.color = '#FFFFFF';

      setTimeout(() => {
        btnEl.innerHTML = originalText;
        btnEl.style.backgroundColor = '';
        btnEl.style.borderColor = '';
        btnEl.style.color = '';
        btnEl.disabled = false;
      }, 1600);
    }

    if (data.success) {
      showToast(data.message || 'Sacred brass item added to your bag!');
      renderCartDrawer(data, data.added_product_id);
    }
  })
  .catch(err => {
    console.error('Error adding quick item:', err);
    if (btnEl) {
      btnEl.innerHTML = originalText;
      btnEl.disabled = false;
    }
  });
}

// Delegated action handlers for drawer stepper & quick-add
function initDrawerDelegatedActions() {
  document.addEventListener('click', function (e) {
    // Stepper Decrease
    const decBtn = e.target.closest('.js-qty-decrease');
    if (decBtn) {
      e.preventDefault();
      const itemId = decBtn.getAttribute('data-id');
      if (itemId) updateCartQuantity(itemId, 'decrease');
      return;
    }

    // Stepper Increase
    const incBtn = e.target.closest('.js-qty-increase');
    if (incBtn) {
      e.preventDefault();
      const itemId = incBtn.getAttribute('data-id');
      if (itemId) updateCartQuantity(itemId, 'increase');
      return;
    }

    // Remove item
    const remBtn = e.target.closest('.js-qty-remove');
    if (remBtn) {
      e.preventDefault();
      const itemId = remBtn.getAttribute('data-id');
      if (itemId) updateCartQuantity(itemId, 'remove');
      return;
    }

    // Quick Add from sidebar
    const quickAddBtn = e.target.closest('.js-drawer-quick-add');
    if (quickAddBtn) {
      e.preventDefault();
      const productId = quickAddBtn.getAttribute('data-product-id');
      if (productId) addQuickItemToCart(productId, quickAddBtn);
      return;
    }
  });
}

// Handle "Make It Yours" clicks on cards
function initMakeItYoursButtons() {
  document.addEventListener('click', function (e) {
    const btn = e.target.closest('.js-add-to-cart');
    if (!btn) return;

    e.preventDefault();
    const productId = btn.getAttribute('data-product-id');
    const originalContent = btn.innerHTML;

    btn.innerHTML = `
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" style="animation: spin 0.8s linear infinite;">
        <circle cx="12" cy="12" r="10" stroke-dasharray="32" stroke-dashoffset="10"></circle>
      </svg>
      <span>Adding...</span>
    `;
    btn.disabled = true;

    const formData = new FormData();
    formData.append('product_id', productId);
    formData.append('quantity', '1');

    fetch('/cart/add/', {
      method: 'POST',
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        'X-CSRFToken': getCookie('csrftoken')
      },
      body: formData
    })
    .then(res => res.json())
    .then(data => {
      btn.innerHTML = `<span>✓ In Your Bag!</span>`;
      btn.style.backgroundColor = '#15803d'; // Success green feedback

      setTimeout(() => {
        btn.innerHTML = originalContent;
        btn.style.backgroundColor = '';
        btn.disabled = false;
      }, 1600);

      if (data.success) {
        showToast(data.message || 'Sacred brass item added to your bag!');
        renderCartDrawer(data, data.added_product_id);
        openCartDrawer();
      }
    })
    .catch(err => {
      console.error('Error adding to cart:', err);
      btn.innerHTML = originalContent;
      btn.disabled = false;
    });
  });
}

// Direct 1-Click Fast Checkout
function buyNowDirect(productId) {
  const qtyInput = document.getElementById('p-qty');
  const qty = qtyInput ? qtyInput.value : '1';

  const formData = new FormData();
  formData.append('product_id', productId);
  formData.append('quantity', qty);

  showToast('Preparing your order for instant checkout...');

  fetch('/cart/add/', {
    method: 'POST',
    headers: {
      'X-Requested-With': 'XMLHttpRequest',
      'X-CSRFToken': getCookie('csrftoken')
    },
    body: formData
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      window.location.href = '/checkout/';
    } else {
      window.location.href = '/checkout/';
    }
  })
  .catch(err => {
    console.error('Error in buy now:', err);
    window.location.href = '/checkout/';
  });
}

// Handle Product Detail Page Form
function initProductDetailForm() {
  const detailForm = document.querySelector('form[action$="/cart/add/"]');
  if (!detailForm) return;

  detailForm.addEventListener('submit', function (e) {
    e.preventDefault();
    const submitBtn = this.querySelector('button[type="submit"]');
    const originalContent = submitBtn ? submitBtn.innerHTML : '';

    if (submitBtn) {
      submitBtn.innerHTML = `<span>Adding to Bag...</span>`;
      submitBtn.disabled = true;
    }

    const formData = new FormData(this);

    fetch(this.action, {
      method: 'POST',
      headers: {
        'X-Requested-With': 'XMLHttpRequest',
        'X-CSRFToken': getCookie('csrftoken')
      },
      body: formData
    })
    .then(res => res.json())
    .then(data => {
      if (submitBtn) {
        submitBtn.innerHTML = `<span>✓ Added to Your Bag!</span>`;
        submitBtn.style.backgroundColor = '#15803d';
        setTimeout(() => {
          submitBtn.innerHTML = originalContent;
          submitBtn.style.backgroundColor = '';
          submitBtn.disabled = false;
        }, 1600);
      }

      if (data.success) {
        showToast(data.message || 'Added to your sacred bag!');
        renderCartDrawer(data, data.added_product_id);
        openCartDrawer();
      }
    })
    .catch(err => {
      console.error('Error on detail form:', err);
      if (submitBtn) {
        submitBtn.innerHTML = originalContent;
        submitBtn.disabled = false;
      }
    });
  });
}

// Real-time updates on full /cart/ page
function initFullCartPageInteractions() {
  // If on /cart/ page, handle update buttons via AJAX
  const cartPage = document.querySelector('[data-page="cart"]');
  // handled dynamically by updateFullCartPageDOM
}

function updateFullCartPageDOM(data) {
  if (!window.location.pathname.includes('/cart')) return;

  const pageSubtotal = document.getElementById('cart-page-subtotal');
  const pageTotal = document.getElementById('cart-page-total');
  if (pageSubtotal) pageSubtotal.textContent = `₹${data.cart_subtotal}`;
  if (pageTotal) pageTotal.textContent = `₹${data.cart_subtotal}`;

  // If cart is empty, reload to show empty state
  if (data.cart_count === 0) {
    window.location.reload();
    return;
  }

  // Update existing row totals and quantities
  const itemsMap = {};
  if (data.items) {
    data.items.forEach(it => {
      itemsMap[it.id] = it;
      const qtyEl = document.getElementById(`cart-page-qty-${it.id}`);
      const rowTotalEl = document.getElementById(`cart-page-rowtotal-${it.id}`);
      if (qtyEl) qtyEl.textContent = it.quantity;
      if (rowTotalEl) rowTotalEl.textContent = `₹${it.subtotal}`;
    });
  }

  // Remove rows that are no longer in cart
  document.querySelectorAll('.cart-page-row').forEach(row => {
    const rowId = row.id.replace('cart-page-row-', '');
    if (!itemsMap[rowId]) {
      row.style.opacity = '0';
      row.style.transform = 'translateX(20px)';
      setTimeout(() => row.remove(), 300);
    }
  });
}

// Live Search Dropdown Suggestions
function initLiveSearch() {
  const searchInput = document.querySelector('.search-input');
  const dropdown = document.querySelector('.search-results-dropdown');
  if (!searchInput || !dropdown) return;

  let debounceTimer;

  searchInput.addEventListener('input', function () {
    clearTimeout(debounceTimer);
    const query = this.value.trim();

    if (query.length < 2) {
      dropdown.style.display = 'none';
      dropdown.innerHTML = '';
      return;
    }

    debounceTimer = setTimeout(() => {
      fetch(`/search/?q=${encodeURIComponent(query)}`, {
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      })
      .then(res => res.json())
      .then(data => {
        if (data.results && data.results.length > 0) {
          let html = '';
          data.results.forEach(item => {
            html += `
              <a href="${item.url}" class="search-result-item">
                <img src="${item.image_url}" alt="${item.name}" class="search-result-thumb">
                <div class="search-result-info">
                  <div class="search-result-title">${item.name}</div>
                  <div class="search-result-sub">${item.subtitle || ''}</div>
                </div>
                <div class="search-result-price">₹${item.price}</div>
              </a>
            `;
          });
          dropdown.innerHTML = html;
          dropdown.style.display = 'block';
        } else {
          dropdown.innerHTML = `<div style="padding: 14px; text-align: center; color: #8F867E; font-size: 13px;">No brass items found for "${query}"</div>`;
          dropdown.style.display = 'block';
        }
      })
      .catch(err => console.error(err));
    }, 250);
  });

  // Close dropdown on outside click
  document.addEventListener('click', function (e) {
    if (!searchInput.contains(e.target) && !dropdown.contains(e.target)) {
      dropdown.style.display = 'none';
    }
  });
}
