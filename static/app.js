const skuList = document.getElementById('sku-list');
const orderForm = document.getElementById('order-form');
const orderResult = document.getElementById('order-result');
const orderInfo = document.getElementById('order-info');

async function fetchJSON(url, options = {}) {
  const res = await fetch(url, options);
  const data = await res.json();
  if (!res.ok) throw new Error(JSON.stringify(data));
  return data;
}

async function loadSkus() {
  try {
    const skus = await fetchJSON('/skus');
    skuList.innerHTML = skus.map(s => `
      <div class="card">
        <strong>${s.name}</strong>
        <p>${s.description}</p>
        <p>₹${s.price} | Stock: ${s.stock}</p>
      </div>
    `).join('');
  } catch (e) {
    skuList.innerHTML = `<p>Failed to load SKUs: ${e.message}</p>`;
  }
}

document.getElementById('refresh-skus').addEventListener('click', loadSkus);

orderForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const fd = new FormData(orderForm);
  try {
    const payload = {
      customer_name: fd.get('customer_name'),
      customer_phone: fd.get('customer_phone'),
      shipping_address: fd.get('shipping_address'),
      items: JSON.parse(fd.get('items_json')),
    };
    const data = await fetchJSON('/orders', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload),
    });
    orderResult.textContent = JSON.stringify(data, null, 2);
  } catch (e2) {
    orderResult.textContent = `Error: ${e2.message}`;
  }
});

document.getElementById('load-order').addEventListener('click', async () => {
  const id = document.getElementById('order-id').value;
  try {
    const data = await fetchJSON(`/orders/${id}`);
    orderInfo.textContent = JSON.stringify(data, null, 2);
  } catch (e) {
    orderInfo.textContent = `Error: ${e.message}`;
  }
});

document.getElementById('track-order').addEventListener('click', async () => {
  const id = document.getElementById('order-id').value;
  try {
    const data = await fetchJSON(`/orders/${id}/track`);
    orderInfo.textContent = JSON.stringify(data, null, 2);
  } catch (e) {
    orderInfo.textContent = `Error: ${e.message}`;
  }
});

document.getElementById('pay-order').addEventListener('click', async () => {
  const id = document.getElementById('order-id').value;
  const amount = document.getElementById('payment-amount').value;
  const method = document.getElementById('payment-method').value;
  try {
    const data = await fetchJSON(`/orders/${id}/payment`, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ amount: Number(amount), method }),
    });
    orderInfo.textContent = JSON.stringify(data, null, 2);
  } catch (e) {
    orderInfo.textContent = `Error: ${e.message}`;
  }
});

loadSkus();
