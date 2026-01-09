// 全局应用功能

// 常量定义
const API_BASE_URL = 'http://localhost:5000/api';

// DOM元素
let notificationDropdown;
let notificationCount;

// 初始化应用
function initApp() {
    // 初始化通知功能
    initNotifications();
    
    // 初始化认证状态
    checkAuthStatus();
    
    // 初始化错误处理
    initErrorHandling();
    
    // 初始化页面特定功能
    initPageSpecificFunctions();
}

// 初始化通知功能
function initNotifications() {
    notificationDropdown = document.getElementById('notificationDropdown');
    
    // 加载通知
    loadNotifications();
    
    // 定期检查新通知
    setInterval(checkNewNotifications, 30000); // 每30秒检查一次
}

// 加载通知
async function loadNotifications() {
    try {
        const response = await fetch(`${API_BASE_URL}/notifications`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const notifications = await response.json();
            renderNotifications(notifications);
        }
    } catch (error) {
        console.error('加载通知失败:', error);
    }
}

// 渲染通知
function renderNotifications(notifications) {
    if (!notificationDropdown) return;
    
    const notificationContainer = notificationDropdown.querySelector('.p-2');
    if (!notificationContainer) return;
    
    // 清空现有通知
    notificationContainer.innerHTML = '';
    
    if (notifications.length === 0) {
        notificationContainer.innerHTML = '<div class="p-3 text-center text-gray-500">暂无通知</div>';
        return;
    }
    
    // 添加新通知
    notifications.forEach(notification => {
        const notificationElement = createNotificationElement(notification);
        notificationContainer.appendChild(notificationElement);
    });
    
    // 更新通知计数
    updateNotificationCount(notifications.length);
}

// 创建通知元素
function createNotificationElement(notification) {
    const element = document.createElement('div');
    element.className = `p-3 rounded-md ${notification.read ? '' : 'bg-blue-50'}`;
    element.innerHTML = `
        <div class="text-sm font-medium text-gray-900">${notification.title}</div>
        <div class="text-xs text-gray-500 mt-1">${notification.content}</div>
        <div class="text-xs text-gray-400 mt-1">${formatNotificationTime(notification.created_at)}</div>
    `;
    
    // 标记为已读
    element.addEventListener('click', () => markNotificationAsRead(notification.id));
    
    return element;
}

// 格式化通知时间
function formatNotificationTime(timestamp) {
    const now = new Date();
    const time = new Date(timestamp);
    const diffMs = now - time;
    const diffSec = Math.floor(diffMs / 1000);
    const diffMin = Math.floor(diffSec / 60);
    const diffHour = Math.floor(diffMin / 60);
    const diffDay = Math.floor(diffHour / 24);
    
    if (diffSec < 60) return '刚刚';
    else if (diffMin < 60) return `${diffMin}分钟前`;
    else if (diffHour < 24) return `${diffHour}小时前`;
    else if (diffDay < 7) return `${diffDay}天前`;
    else return time.toLocaleDateString('zh-CN');
}

// 更新通知计数
function updateNotificationCount(count) {
    notificationCount = document.querySelector('#notificationBtn .absolute');
    if (!notificationCount) return;
    
    if (count > 0) {
        notificationCount.textContent = count;
        notificationCount.classList.remove('hidden');
    } else {
        notificationCount.classList.add('hidden');
    }
}

// 标记通知为已读
async function markNotificationAsRead(notificationId) {
    try {
        await fetch(`${API_BASE_URL}/notifications/${notificationId}/read`, {
            method: 'PUT',
            credentials: 'include',
            headers: {
                'Content-Type': 'application/json'
            }
        });
    } catch (error) {
        console.error('标记通知已读失败:', error);
    }
}

// 检查新通知
async function checkNewNotifications() {
    try {
        const response = await fetch(`${API_BASE_URL}/notifications/unread`, {
            credentials: 'include'
        });
        
        if (response.ok) {
            const unreadCount = await response.json();
            updateNotificationCount(unreadCount);
        }
    } catch (error) {
        console.error('检查新通知失败:', error);
    }
}

// 添加新通知
function addNotification(title, content) {
    const notification = {
        id: Date.now(),
        title: title,
        content: content,
        created_at: new Date().toISOString(),
        read: false
    };
    
    const notificationContainer = notificationDropdown.querySelector('.p-2');
    if (notificationContainer) {
        const notificationElement = createNotificationElement(notification);
        notificationContainer.insertBefore(notificationElement, notificationContainer.firstChild);
        
        // 更新通知计数
        const currentCount = parseInt(notificationCount.textContent || '0') + 1;
        updateNotificationCount(currentCount);
    }
}

// 检查认证状态
async function checkAuthStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/auth/check`, {
            credentials: 'include'
        });
        
        if (!response.ok) {
            // 未认证，重定向到登录页
            window.location.href = 'index.html';
        } else {
            // 已认证，加载用户信息
            const user = await response.json();
            updateUserInfo(user);
        }
    } catch (error) {
        console.error('检查认证状态失败:', error);
        // 网络错误，尝试刷新页面
        setTimeout(() => window.location.reload(), 1000);
    }
}

// 更新用户信息
function updateUserInfo(user) {
    const userNameElement = document.querySelector('#userMenu span.ml-2');
    const userAvatarElement = document.querySelector('#userMenu img');
    
    if (userNameElement) {
        userNameElement.textContent = user.username;
    }
    
    if (userAvatarElement) {
        // 如果有头像URL就使用，否则使用默认头像
        if (user.avatar) {
            userAvatarElement.src = user.avatar;
        } else {
            userAvatarElement.src = `https://picsum.photos/200/200?random=${user.id}`;
        }
        userAvatarElement.alt = user.username;
    }
}

// 初始化错误处理
function initErrorHandling() {
    // 全局错误处理
    window.addEventListener('error', (e) => {
        console.error('全局错误:', e.error);
        // 可以在这里添加错误报告逻辑
    });
    
    // Promise错误处理
    window.addEventListener('unhandledrejection', (e) => {
        console.error('未处理的Promise错误:', e.reason);
        // 可以在这里添加错误报告逻辑
    });
}

// 初始化页面特定功能
function initPageSpecificFunctions() {
    const currentPage = window.location.pathname.split('/').pop();
    
    switch (currentPage) {
        case 'index.html':
            // 登录页逻辑
            break;
        case 'resume-upload.html':
            // 简历上传页逻辑已在单独文件中
            break;
        case 'jd-management.html':
            // JD管理页逻辑
            break;
        case 'matching.html':
            // 匹配结果页逻辑
            break;
        case 'dashboard.html':
            // 仪表盘逻辑
            break;
        default:
            break;
    }
}

// API请求封装
async function apiRequest(url, options = {}) {
    const defaultOptions = {
        credentials: 'include',
        headers: {
            'Content-Type': 'application/json'
        }
    };
    
    const mergedOptions = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(`${API_BASE_URL}${url}`, mergedOptions);
        
        // 解析响应
        const contentType = response.headers.get('content-type');
        let data;
        if (contentType && contentType.includes('application/json')) {
            data = await response.json();
        } else {
            data = await response.text();
        }
        
        // 检查响应状态
        if (!response.ok) {
            const error = new Error(data.message || '请求失败');
            error.status = response.status;
            error.data = data;
            throw error;
        }
        
        return data;
    } catch (error) {
        console.error('API请求错误:', error);
        
        // 处理认证错误
        if (error.status === 401) {
            showAlert('登录已过期，请重新登录', 'error');
            setTimeout(() => window.location.href = 'index.html', 2000);
        } else {
            // 显示错误信息
            showAlert(error.message || '请求失败，请稍后重试', 'error');
        }
        
        throw error;
    }
}

// 显示加载指示器
function showLoader(element) {
    if (element) {
        element.innerHTML = '<div class="flex justify-center items-center"><div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div></div>';
    }
}

// 隐藏加载指示器
function hideLoader(element, originalContent = '') {
    if (element) {
        element.innerHTML = originalContent;
    }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', initApp);

// 显示提示信息
function showAlert(message, type = 'info') {
    // 创建提示元素
    const alertElement = document.createElement('div');
    alertElement.className = `fixed top-4 right-4 px-4 py-3 rounded-md shadow-lg z-50 max-w-sm transition-all duration-300 ease-in-out transform translate-x-full`;
    
    // 根据类型设置样式
    switch (type) {
        case 'success':
            alertElement.className += ' bg-green-100 border border-green-400 text-green-700';
            break;
        case 'error':
            alertElement.className += ' bg-red-100 border border-red-400 text-red-700';
            break;
        case 'warning':
            alertElement.className += ' bg-yellow-100 border border-yellow-400 text-yellow-700';
            break;
        default:
            alertElement.className += ' bg-blue-100 border border-blue-400 text-blue-700';
    }
    
    // 设置内容
    alertElement.innerHTML = `
        <div class="flex items-center">
            <div class="mr-3">
                ${type === 'success' ? '✅' : type === 'error' ? '❌' : type === 'warning' ? '⚠️' : 'ℹ️'}
            </div>
            <div class="text-sm font-medium">${message}</div>
        </div>
    `;
    
    // 添加到页面
    document.body.appendChild(alertElement);
    
    // 显示动画
    setTimeout(() => {
        alertElement.classList.remove('translate-x-full');
    }, 100);
    
    // 3秒后自动隐藏
    setTimeout(() => {
        alertElement.classList.add('translate-x-full');
        // 动画结束后移除元素
        setTimeout(() => {
            alertElement.remove();
        }, 300);
    }, 3000);
}
