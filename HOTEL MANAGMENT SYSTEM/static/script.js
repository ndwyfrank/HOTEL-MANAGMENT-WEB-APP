const wrapper = document.querySelector('.wrapper');
const loginLink = document.querySelector('.login-link');
const registerLink = document.querySelector('.register-link');

// Open register form
registerLink.addEventListener('click', () => {
    wrapper.classList.add('active');
});

// Go back to login form
loginLink.addEventListener('click', () => {
    wrapper.classList.remove('active');
});
