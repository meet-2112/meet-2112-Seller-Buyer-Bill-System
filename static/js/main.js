/**
 * Seller Buyer Bill System - Frontend Interactions & Dynamic Bill Calculator
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Auto-dismiss alerts
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            alert.style.transition = 'all 0.4s ease';
            setTimeout(() => alert.remove(), 400);
        }, 5000);
    });

    // 2. Initialize Dynamic Bill Builder if present on the page
    initBillCalculator();

    // 3. Initialize Copy-to-Clipboard buttons
    initCopyButtons();
});

/**
 * Dynamic Bill Item Calculator
 */
function initBillCalculator() {
    const itemsTableBody = document.getElementById('bill-items-body');
    if (!itemsTableBody) return;

    const addRowBtn = document.getElementById('add-item-btn');
    const taxInput = document.getElementById('tax-amount-input');
    const subtotalDisplay = document.getElementById('subtotal-display');
    const taxDisplay = document.getElementById('tax-display');
    const grandTotalDisplay = document.getElementById('grand-total-display');

    // Calculate totals across all rows
    function calculateBillTotals() {
        let subtotal = 0;
        const rows = itemsTableBody.querySelectorAll('.bill-item-row');

        rows.forEach(row => {
            const qtyInput = row.querySelector('.item-qty');
            const priceInput = row.querySelector('.item-price');
            const rowTotalDisplay = row.querySelector('.item-row-total');

            const qty = parseFloat(qtyInput?.value) || 0;
            const price = parseFloat(priceInput?.value) || 0;
            const total = qty * price;

            if (rowTotalDisplay) {
                rowTotalDisplay.textContent = '₹' + total.toFixed(2);
            }
            subtotal += total;
        });

        const tax = parseFloat(taxInput?.value) || 0;
        const grandTotal = subtotal + tax;

        if (subtotalDisplay) subtotalDisplay.textContent = '₹' + subtotal.toFixed(2);
        if (taxDisplay) taxDisplay.textContent = '₹' + tax.toFixed(2);
        if (grandTotalDisplay) grandTotalDisplay.textContent = '₹' + grandTotal.toFixed(2);
    }

    // Bind event listeners to a row
    function attachRowEvents(row) {
        const productSelect = row.querySelector('.item-product-select');
        const priceInput = row.querySelector('.item-price');
        const qtyInput = row.querySelector('.item-qty');
        const removeBtn = row.querySelector('.remove-row-btn');

        if (productSelect) {
            productSelect.addEventListener('change', () => {
                const selectedOption = productSelect.options[productSelect.selectedIndex];
                const price = selectedOption.getAttribute('data-price');
                const stock = selectedOption.getAttribute('data-stock');

                if (price && priceInput) {
                    priceInput.value = parseFloat(price).toFixed(2);
                }
                if (stock && qtyInput) {
                    qtyInput.setAttribute('max', stock);
                }
                calculateBillTotals();
            });
        }

        if (qtyInput) {
            qtyInput.addEventListener('input', calculateBillTotals);
        }

        if (priceInput) {
            priceInput.addEventListener('input', calculateBillTotals);
        }

        if (removeBtn) {
            removeBtn.addEventListener('click', () => {
                const totalRows = itemsTableBody.querySelectorAll('.bill-item-row').length;
                if (totalRows > 1) {
                    row.remove();
                    calculateBillTotals();
                } else {
                    alert('At least one product item is required in the bill.');
                }
            });
        }
    }

    // Attach to existing initial rows
    itemsTableBody.querySelectorAll('.bill-item-row').forEach(attachRowEvents);

    // Add row button handler
    if (addRowBtn) {
        addRowBtn.addEventListener('click', () => {
            const firstRow = itemsTableBody.querySelector('.bill-item-row');
            if (!firstRow) return;

            const newRow = firstRow.cloneNode(true);
            
            // Reset inputs in cloned row
            const productSelect = newRow.querySelector('.item-product-select');
            const priceInput = newRow.querySelector('.item-price');
            const qtyInput = newRow.querySelector('.item-qty');
            const rowTotalDisplay = newRow.querySelector('.item-row-total');

            if (productSelect) productSelect.selectedIndex = 0;
            if (priceInput) priceInput.value = '';
            if (qtyInput) qtyInput.value = '1';
            if (rowTotalDisplay) rowTotalDisplay.textContent = '₹0.00';

            itemsTableBody.appendChild(newRow);
            attachRowEvents(newRow);
            calculateBillTotals();
        });
    }

    if (taxInput) {
        taxInput.addEventListener('input', calculateBillTotals);
    }

    // Initial calculation
    calculateBillTotals();
}

/**
 * Copy to Clipboard Handler
 */
function initCopyButtons() {
    document.querySelectorAll('[data-copy-text]').forEach(button => {
        button.addEventListener('click', () => {
            const textToCopy = button.getAttribute('data-copy-text');
            if (textToCopy) {
                navigator.clipboard.writeText(textToCopy).then(() => {
                    const originalText = button.innerHTML;
                    button.innerHTML = '✓ Copied!';
                    button.classList.add('btn-success');
                    setTimeout(() => {
                        button.innerHTML = originalText;
                        button.classList.remove('btn-success');
                    }, 2000);
                }).catch(err => {
                    console.error('Failed to copy text: ', err);
                });
            }
        });
    });
}
