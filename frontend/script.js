const API_BASE = 'http://localhost:41008/api';

const api = {
    async fetch(url, options = {}) {
        options.credentials = 'include';
        options.headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };
        const response = await fetch(`${API_BASE}${url}`, options);
        if (response.status === 401 && !url.includes('/login')) {
            window.location.href = '/login.html';
            return;
        }
        return response.json();
    },
    async get(url) { return this.fetch(url, { method: 'GET' }); },
    async post(url, data) { return this.fetch(url, { method: 'POST', body: JSON.stringify(data) }); },
    async put(url, data) { return this.fetch(url, { method: 'PUT', body: JSON.stringify(data) }); },
    async delete(url) { return this.fetch(url, { method: 'DELETE' }); }
};

// UI Components
const UI = {
    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `fixed bottom-8 right-8 px-6 py-4 rounded-xl shadow-2xl translate-y-20 transition-all duration-300 z-50 flex items-center gap-3 backdrop-blur-md border border-white/10 ${
            type === 'error' ? 'bg-red-500/90 text-white' : 'bg-emerald-500/90 text-white'
        }`;
        // Add icon based on type
        const icon = type === 'error' 
            ? '<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>'
            : '<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path></svg>';
            
        toast.innerHTML = `${icon}<span class="font-medium tracking-wide">${message}</span>`;
        document.body.appendChild(toast);
        setTimeout(() => toast.classList.remove('translate-y-20'), 10);
        setTimeout(() => {
            toast.classList.add('translate-y-20', 'opacity-0');
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    },

    async confirm(message, onConfirm, options = {}) {
        const { confirmText = '确认', confirmType = 'danger' } = options;
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-black/40 backdrop-blur-md flex items-center justify-center z-50 animate-fade-in';
        
        let iconClass, btnClass;
        if (confirmType === 'danger') {
            iconClass = 'bg-red-100 dark:bg-red-900/30 text-red-500';
            btnClass = 'bg-red-500 hover:bg-red-600 text-white shadow-red-500/30';
        } else {
            iconClass = 'bg-blue-100 dark:bg-blue-900/30 text-blue-500';
            btnClass = 'bg-blue-500 hover:bg-blue-600 text-white shadow-blue-500/30';
        }

        modal.innerHTML = `
            <div class="bg-white/90 dark:bg-slate-800/90 p-8 rounded-2xl shadow-2xl max-w-sm w-full mx-4 transform transition-all animate-scale-up border border-white/20 dark:border-slate-700">
                <div class="w-12 h-12 ${iconClass} rounded-full flex items-center justify-center mb-4 mx-auto">
                    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>
                </div>
                <h3 class="text-xl font-bold mb-2 dark:text-white text-center">需要确认</h3>
                <p class="text-gray-500 dark:text-gray-400 mb-8 text-center text-sm">${message}</p>
                <div class="flex justify-center gap-3">
                    <button id="cancel-confirm" class="px-5 py-2.5 bg-gray-100 hover:bg-gray-200 dark:bg-slate-700 dark:hover:bg-slate-600 text-gray-700 dark:text-gray-200 rounded-xl transition-colors font-medium text-sm">取消</button>
                    <button id="do-confirm" class="px-5 py-2.5 ${btnClass} rounded-xl font-medium transition-all shadow-lg text-sm active:scale-95">${confirmText}</button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);

        return new Promise((resolve) => {
            modal.querySelector('#cancel-confirm').onclick = () => {
                modal.remove();
                resolve(false);
            };
            modal.querySelector('#do-confirm').onclick = async () => {
                modal.remove();
                await onConfirm();
                resolve(true);
            };
        });
    },

    // Backward compatibility shim
    async confirmDelete(onConfirm) {
        return this.confirm('此操作无法撤销，文章将被永久移除。', onConfirm, { confirmText: '确认删除', confirmType: 'danger' });
    }
};

// Night Mode logic
function initTheme() {
    const theme = localStorage.getItem('theme') || 'light';
    if (theme === 'dark') {
        document.documentElement.classList.add('dark');
    } else {
        document.documentElement.classList.remove('dark');
    }
}

function toggleTheme() {
    const isDark = document.documentElement.classList.toggle('dark');
    const theme = isDark ? 'dark' : 'light';
    localStorage.setItem('theme', theme);
    // If logged in, sync with backend
    api.post('/user/theme', { theme }).catch(() => {});
}

window.onload = () => {
    initTheme();
    // Common nav logic
    const user = JSON.parse(localStorage.getItem('user'));
    const navRight = document.getElementById('nav-right');
    if (navRight) {
        if (user) {
            navRight.innerHTML = `
                <div class="flex items-center gap-4">
                    <span class="text-gray-600 dark:text-gray-300 hidden md:block text-sm">你好, <strong>${user.username}</strong></span>
                    <a href="/profile.html" class="nav-link text-gray-600 dark:text-gray-300 hover:text-primary transition-colors text-sm">个人中心</a>
                    ${user.role === 'admin' ? '<a href="/admin.html" class="nav-link text-gray-600 dark:text-gray-300 hover:text-accent transition-colors text-sm">后台管理</a>' : ''}
                    <button onclick="handleLogout()" class="px-4 py-2 bg-red-50 text-red-500 hover:bg-red-100 dark:bg-red-500/10 dark:text-red-400 dark:hover:bg-red-500/20 rounded-lg transition-all text-sm font-medium">退出</button>
                </div>
            `;
        } else {
            navRight.innerHTML = `
                <div class="flex items-center gap-3">
                    <a href="/login.html" class="text-sm font-medium text-gray-600 dark:text-gray-300 hover:text-primary transition-colors">登录</a>
                    <a href="/register.html" class="px-5 py-2 bg-primary hover:bg-blue-600 text-white rounded-full text-sm font-bold transition-all shadow-lg shadow-blue-500/30 hover:shadow-blue-500/40 transform hover:-translate-y-0.5">免费注册</a>
                </div>
            `;
        }
    }
};

async function handleLogout() {
    await api.post('/logout');
    localStorage.removeItem('user');
    window.location.href = '/login.html';
}
