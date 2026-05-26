const expenseLogForm = document.getElementById('expense-log-form');
const monthlyLimitInput = document.getElementById('monthly-limit');
const setLimitButton = document.querySelector('button');
const errorMessages = document.querySelector('.error-messages');

expenseLogForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const title = document.getElementById('title').value;
    const amount = document.getElementById('amount').value;
    const category = document.getElementById('category').value;

    if (title && amount && category) {
        // Add expense log to data table
        const dataTable = document.querySelector('table tbody');
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${title}</td>
            <td>$${amount}</td>
            <td>${category}</td>
        `;
        dataTable.appendChild(row);
    } else {
        errorMessages.textContent = 'Please fill in all fields';
    }
});

setLimitButton.addEventListener('click', () => {
    const monthlyLimit = monthlyLimitInput.value;
    if (monthlyLimit) {
        // Update remaining budget
        const remainingBudget = document.querySelector('.remaining-budget');
        remainingBudget.textContent = `Remaining Budget: $${monthlyLimit}`;
    } else {
        errorMessages.textContent = 'Please enter a monthly limit';
    }
});
