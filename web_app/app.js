// Initialize Telegram Web App
const tg = window.Telegram.WebApp;
tg.ready();
tg.expand();

// Product data - 6 products for the cake shop
const products = [
    { id: 1, name: 'Классик', price: 1500, emoji: '🎂', quantity: 0 },
    { id: 2, name: 'Шоколад', price: 1600, emoji: '🍫', quantity: 0 },
    { id: 3, name: 'Ягодный', price: 1700, emoji: '🍓', quantity: 0 },
    { id: 4, name: 'Капкейки (6 шт)', price: 900, emoji: '🧁', quantity: 0 },
    { id: 5, name: 'Макаронс (12 шт)', price: 1200, emoji: '🍪', quantity: 0 },
    { id: 6, name: 'Эклеры (4 шт)', price: 800, emoji: '🥐', quantity: 0 }
];

// DOM elements
const productsGrid = document.getElementById('productsGrid');
const totalCount = document.getElementById('totalCount');
const orderButton = document.getElementById('orderButton');

// Render products
function renderProducts() {
    productsGrid.innerHTML = products.map(product => `
        <div class="product-card" data-id="${product.id}">
            <div class="product-emoji">${product.emoji}</div>
            <div class="product-name">${product.name}</div>
            <div class="product-price">${product.price} ₽</div>
            <div class="quantity-controls">
                <button class="qty-btn minus" data-id="${product.id}" ${product.quantity === 0 ? 'disabled' : ''}>−</button>
                <span class="quantity">${product.quantity}</span>
                <button class="qty-btn plus" data-id="${product.id}">+</button>
            </div>
        </div>
    `).join('');
}

// Update total count display
function updateTotal() {
    const total = products.reduce((sum, p) => sum + p.quantity, 0);
    const totalPrice = products.reduce((sum, p) => sum + (p.quantity * p.price), 0);

    if (total === 0) {
        totalCount.textContent = '0 товаров';
        orderButton.disabled = true;
    } else {
        const itemWord = getItemWord(total);
        totalCount.textContent = `${total} ${itemWord} • ${totalPrice} ₽`;
        orderButton.disabled = false;
    }
}

// Russian pluralization for "товар"
function getItemWord(count) {
    const lastTwo = count % 100;
    const lastOne = count % 10;

    if (lastTwo >= 11 && lastTwo <= 19) return 'товаров';
    if (lastOne === 1) return 'товар';
    if (lastOne >= 2 && lastOne <= 4) return 'товара';
    return 'товаров';
}

// Handle quantity changes
function handleQuantityChange(productId, delta) {
    const product = products.find(p => p.id === productId);
    if (!product) return;

    product.quantity = Math.max(0, product.quantity + delta);
    renderProducts();
    updateTotal();

    // Haptic feedback
    if (tg.HapticFeedback) {
        tg.HapticFeedback.impactOccurred('light');
    }
}

// Event delegation for quantity buttons
productsGrid.addEventListener('click', (e) => {
    const btn = e.target.closest('.qty-btn');
    if (!btn) return;

    const productId = parseInt(btn.dataset.id);
    const delta = btn.classList.contains('plus') ? 1 : -1;
    handleQuantityChange(productId, delta);
});

// Order button click handler
orderButton.addEventListener('click', () => {
    const orderedItems = products.filter(p => p.quantity > 0);

    if (orderedItems.length === 0) return;

    // Build order message
    let orderMessage = '🛒 Новый заказ:\n\n';
    let totalPrice = 0;

    orderedItems.forEach(item => {
        const itemTotal = item.quantity * item.price;
        totalPrice += itemTotal;
        orderMessage += `${item.emoji} ${item.name} — ${item.quantity} шт. (${itemTotal} ₽)\n`;
    });

    orderMessage += `\n💰 Итого: ${totalPrice} ₽`;

    // Send data to bot
    try {
        tg.sendData(JSON.stringify({
            type: 'order',
            items: orderedItems.map(p => ({
                id: p.id,
                name: p.name,
                quantity: p.quantity,
                price: p.price
            })),
            total: totalPrice,
            message: orderMessage
        }));

        // Explicitly close the app
        setTimeout(() => {
            tg.close();
        }, 1000);

    } catch (error) {
        alert("Error sending data: " + error.message);
    }
});

// Initialize
renderProducts();
updateTotal();
