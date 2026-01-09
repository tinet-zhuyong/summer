// 简历上传功能实现

// 常量定义
const MAX_FILE_SIZE = 20 * 1024 * 1024; // 20MB
const MAX_BATCH_COUNT = 50; // 单次批量上限
const SUPPORTED_FORMATS = {
    'pdf': ['application/pdf'],
    'doc': ['application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'],
    'image': ['image/jpeg', 'image/png', 'image/jpg']
};

// DOM元素
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const folderInput = document.getElementById('folderInput');
const selectFileBtn = document.getElementById('selectFileBtn');
const selectFolderBtn = document.getElementById('selectFolderBtn');
const uploadList = document.getElementById('uploadList');
const fileListContainer = document.getElementById('fileListContainer');
const uploadBtn = document.getElementById('uploadBtn');
const notificationBtn = document.getElementById('notificationBtn');
const notificationDropdown = document.getElementById('notificationDropdown');
const userMenu = document.getElementById('userMenu');
const userMenuDropdown = document.getElementById('userMenuDropdown');

// 全局变量
let selectedFiles = [];
const API_BASE_URL = 'http://localhost:5000/api';

// 解析记录相关变量
let parsedRecords = [];
let currentPage = 1;
const recordsPerPage = 10;

// 初始化事件监听函数已在文件末尾定义

// 处理文件选择
function handleFileSelect(e) {
    const files = Array.from(e.target.files);
    processFiles(files);
}

// 处理文件夹选择
function handleFolderSelect(e) {
    const files = Array.from(e.target.files);
    processFiles(files);
}

// 处理拖拽事件
function handleDragOver(e) {
    e.preventDefault();
    dropZone.classList.add('border-blue-500');
    dropZone.classList.add('bg-blue-50');
}

function handleDragLeave(e) {
    e.preventDefault();
    dropZone.classList.remove('border-blue-500');
    dropZone.classList.remove('bg-blue-50');
}

function handleDrop(e) {
    e.preventDefault();
    dropZone.classList.remove('border-blue-500');
    dropZone.classList.remove('bg-blue-50');
    
    const files = Array.from(e.dataTransfer.files);
    processFiles(files);
}

// 处理文件列表
function processFiles(files) {
    // 检查文件数量
    if (selectedFiles.length + files.length > MAX_BATCH_COUNT) {
        showAlert(`单次上传文件数量不能超过${MAX_BATCH_COUNT}个`, 'error');
        return;
    }
    
    const validFiles = [];
    const invalidFiles = [];
    
    // 验证文件
    files.forEach(file => {
        if (validateFile(file)) {
            validFiles.push(file);
        } else {
            invalidFiles.push(file);
        }
    });
    
    // 添加有效文件
    selectedFiles.push(...validFiles);
    
    // 显示无效文件提示
    if (invalidFiles.length > 0) {
        const invalidNames = invalidFiles.map(f => f.name).join(', ');
        showAlert(`以下文件无效：${invalidNames}`, 'error');
    }
    
    // 更新文件列表显示
    updateFileList();
}

// 验证文件
function validateFile(file) {
    // 检查文件大小
    if (file.size > MAX_FILE_SIZE) {
        return false;
    }
    
    // 检查文件格式
    const fileType = file.type;
    const extension = file.name.split('.').pop().toLowerCase();
    
    if (extension === 'pdf' && SUPPORTED_FORMATS.pdf.includes(fileType)) {
        return true;
    } else if ((extension === 'doc' || extension === 'docx') && SUPPORTED_FORMATS.doc.includes(fileType)) {
        return true;
    } else if ((extension === 'jpg' || extension === 'jpeg' || extension === 'png') && SUPPORTED_FORMATS.image.includes(fileType)) {
        return true;
    }
    
    return false;
}

// 更新文件列表显示
function updateFileList() {
    if (selectedFiles.length === 0) {
        uploadList.classList.add('hidden');
        return;
    }
    
    uploadList.classList.remove('hidden');
    fileListContainer.innerHTML = '';
    
    selectedFiles.forEach((file, index) => {
        const fileItem = createFileItem(file, index);
        fileListContainer.appendChild(fileItem);
    });
}

// 创建文件列表项
function createFileItem(file, index) {
    const fileItem = document.createElement('div');
    fileItem.className = 'flex items-center justify-between p-3 bg-gray-50 rounded-md';
    fileItem.innerHTML = `
        <div class="flex items-center">
            <div class="mr-3 text-gray-500">
                ${getFileIcon(file.name.split('.').pop().toLowerCase())}
            </div>
            <div>
                <div class="text-sm font-medium text-gray-900">${file.name}</div>
                <div class="text-xs text-gray-500">${formatFileSize(file.size)}</div>
            </div>
        </div>
        <div class="flex items-center">
            <div class="mr-3 text-xs text-gray-400">等待上传</div>
            <button class="text-red-500 hover:text-red-700" onclick="removeFile(${index})">
                <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
                </svg>
            </button>
        </div>
    `;
    return fileItem;
}

// 获取文件图标
function getFileIcon(extension) {
    switch (extension.toLowerCase()) {
        case 'pdf':
            return '<svg class="h-5 w-5" fill="currentColor" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /><polyline points="10 9 9 9 8 9" /></svg>';
        case 'doc':
        case 'docx':
            return '<svg class="h-5 w-5" fill="currentColor" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /><polyline points="10 9 9 9 8 9" /></svg>';
        case 'jpg':
        case 'jpeg':
        case 'png':
            return '<svg class="h-5 w-5" fill="currentColor" viewBox="0 0 24 24"><path d="M21 19V5a2 2 0 00-2-2H5a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2zM8.5 13.5l2.5 3 3.5-4.5 4.5 6H5l3.5-4.5z" /></svg>';
        default:
            return '<svg class="h-5 w-5" fill="currentColor" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /><polyline points="10 9 9 9 8 9" /></svg>';
    }
}

// 格式化文件大小
function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    else if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
    else return (bytes / 1048576).toFixed(1) + ' MB';
}

// 移除文件
function removeFile(index) {
    selectedFiles.splice(index, 1);
    updateFileList();
}

// 开始上传
async function startUpload() {
    if (selectedFiles.length === 0) {
        showAlert('请先选择文件', 'warning');
        return;
    }
    
    // 禁用上传按钮
    uploadBtn.disabled = true;
    uploadBtn.textContent = '上传中...';
    
    try {
        // 创建FormData
        const formData = new FormData();
        selectedFiles.forEach(file => {
            formData.append('files', file);
        });
        
        // 发送上传请求
        const response = await fetch('http://localhost:5000/api/resume/upload', {
            method: 'POST',
            body: formData,
            // 不设置Content-Type，让浏览器自动处理
        });
        
        const result = await response.json();
        
        if (response.ok) {
            const uploadedCount = selectedFiles.length;
            showAlert('上传成功', 'success');
            // 清空选择的文件
            selectedFiles = [];
            updateFileList();
            // 添加通知
            addNotification(`${uploadedCount}份简历已开始解析`);
        } else {
            showAlert(result.message || '上传失败', 'error');
        }
    } catch (error) {
        console.error('上传错误:', error);
        showAlert('上传失败，请检查网络连接', 'error');
    } finally {
        // 恢复上传按钮
        uploadBtn.disabled = false;
        uploadBtn.textContent = '开始上传';
    }
}



// 切换通知下拉菜单
function toggleNotificationDropdown() {
    notificationDropdown.classList.toggle('hidden');
    userMenuDropdown.classList.add('hidden');
}

// 切换用户菜单下拉菜单
function toggleUserMenuDropdown() {
    userMenuDropdown.classList.toggle('hidden');
    notificationDropdown.classList.add('hidden');
}

// 添加通知
function addNotification(message) {
    const notification = document.createElement('div');
    notification.className = 'p-3 hover:bg-gray-100 rounded-md';
    notification.innerHTML = `
        <div class="text-sm font-medium text-gray-900">${message}</div>
        <div class="text-xs text-gray-500 mt-1">刚刚</div>
    `;
    
    const notificationContainer = notificationDropdown.querySelector('.p-2');
    notificationContainer.insertBefore(notification, notificationContainer.firstChild);
}



// 加载解析记录
async function loadParsedRecords(page = 1, filters = {}) {
    try {
        const urlParams = new URLSearchParams({
            page: page,
            per_page: recordsPerPage,
            ...filters
        });
        
        const response = await fetch(`${API_BASE_URL}/resume?${urlParams.toString()}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                // 添加JWT token
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            parsedRecords = data.resumes;
            currentPage = page;
            updateParsedRecordsTable(data);
        } else {
            showAlert('加载解析记录失败', 'error');
        }
    } catch (error) {
        console.error('加载解析记录错误:', error);
        showAlert('加载解析记录失败，请检查网络连接', 'error');
    }
}

// 更新解析记录表格
function updateParsedRecordsTable(data) {
    const tbody = document.querySelector('#parsedRecordsTable tbody');
    tbody.innerHTML = '';
    
    if (parsedRecords.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="px-6 py-4 text-center text-gray-500">暂无解析记录</td>
            </tr>
        `;
        return;
    }
    
    parsedRecords.forEach(record => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">${record.filename}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">${getFormatDisplay(record.file_format)}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">${formatFileSize(record.file_size)}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">${record.upload_time}</td>
            <td class="px-6 py-4 whitespace-nowrap">
                <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${getStatusClass(record.status)}">
                    ${getStatusDisplay(record.status)}
                </span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <a href="#" class="text-blue-600 hover:text-blue-500 mr-3" onclick="viewRecordDetail(${record.id})">查看详情</a>
                <a href="#" class="text-red-600 hover:text-red-500" onclick="deleteRecord(${record.id})">删除</a>
            </td>
        `;
        tbody.appendChild(tr);
    });
    
    // 更新分页
    updatePagination(data);
}

// 获取格式显示
function getFormatDisplay(format) {
    switch (format.toLowerCase()) {
        case 'pdf': return 'PDF';
        case 'doc': case 'docx': return 'Word';
        case 'jpg': case 'jpeg': case 'png': return '图片';
        default: return format;
    }
}

// 获取状态类名
function getStatusClass(status) {
    switch (status) {
        case 'success': return 'bg-green-100 text-green-800';
        case 'failed': return 'bg-red-100 text-red-800';
        case 'pending': return 'bg-yellow-100 text-yellow-800';
        default: return 'bg-gray-100 text-gray-800';
    }
}

// 获取状态显示
function getStatusDisplay(status) {
    switch (status) {
        case 'success': return '成功';
        case 'failed': return '失败';
        case 'pending': return '待解析';
        default: return status;
    }
}

// 更新分页
function updatePagination(data) {
    const paginationContainer = document.querySelector('.pagination');
    const totalPages = data.pages;
    
    if (totalPages <= 1) {
        paginationContainer.classList.add('hidden');
        return;
    }
    
    paginationContainer.classList.remove('hidden');
    
    // 简单的分页实现
    // 实际项目中应该有更完整的分页逻辑
}

// 查看记录详情
async function viewRecordDetail(recordId) {
    try {
        const response = await fetch(`${API_BASE_URL}/resume/${recordId}`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const record = await response.json();
            // 这里可以打开详情弹窗
            console.log('记录详情:', record);
            showAlert('查看详情功能开发中', 'info');
        } else {
            showAlert('获取记录详情失败', 'error');
        }
    } catch (error) {
        console.error('获取记录详情错误:', error);
        showAlert('获取记录详情失败，请检查网络连接', 'error');
    }
}

// 删除记录
async function deleteRecord(recordId) {
    if (confirm('确定要删除这条记录吗？')) {
        try {
            const response = await fetch(`${API_BASE_URL}/resume/${recordId}`, {
                method: 'DELETE',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                }
            });
            
            if (response.ok) {
                showAlert('删除成功', 'success');
                loadParsedRecords(currentPage);
            } else {
                showAlert('删除失败', 'error');
            }
        } catch (error) {
            console.error('删除记录错误:', error);
            showAlert('删除失败，请检查网络连接', 'error');
        }
    }
}

// 导出记录
async function exportRecords() {
    try {
        const response = await fetch(`${API_BASE_URL}/resume/export`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            // 创建下载链接
            const url = window.URL.createObjectURL(await response.blob());
            const a = document.createElement('a');
            a.href = url;
            a.download = `解析记录_${new Date().toISOString().split('T')[0]}.xlsx`;
            document.body.appendChild(a);
            a.click();
            a.remove();
            showAlert('导出成功', 'success');
        } else {
            showAlert('导出失败', 'error');
        }
    } catch (error) {
        console.error('导出记录错误:', error);
        showAlert('导出失败，请检查网络连接', 'error');
    }
}

// 应用筛选
function applyFilters() {
    const dateFilter = document.getElementById('dateFilter').value;
    const formatFilter = document.getElementById('formatFilter').value;
    const statusFilter = document.getElementById('statusFilter').value;
    
    const filters = {};
    if (dateFilter) {
        // 将日期格式转换为范围查询
        const date = new Date(dateFilter);
        const nextDay = new Date(date);
        nextDay.setDate(nextDay.getDate() + 1);
        filters.upload_time_start = date.toISOString().split('T')[0] + ' 00:00:00';
        filters.upload_time_end = nextDay.toISOString().split('T')[0] + ' 00:00:00';
    }
    if (formatFilter) {
        filters.format = formatFilter;
    }
    if (statusFilter) {
        filters.status = statusFilter;
    }
    
    loadParsedRecords(1, filters);
}

// 初始化事件监听
function initEventListeners() {
    // 文件选择按钮
    selectFileBtn.addEventListener('click', () => fileInput.click());
    selectFolderBtn.addEventListener('click', () => folderInput.click());
    
    // 文件输入变化
    fileInput.addEventListener('change', handleFileSelect);
    folderInput.addEventListener('change', handleFolderSelect);
    
    // 拖拽事件
    dropZone.addEventListener('dragover', handleDragOver);
    dropZone.addEventListener('dragleave', handleDragLeave);
    dropZone.addEventListener('drop', handleDrop);
    
    // 开始上传
    uploadBtn.addEventListener('click', startUpload);
    
    // 通知和用户菜单
    notificationBtn.addEventListener('click', toggleNotificationDropdown);
    userMenu.addEventListener('click', toggleUserMenuDropdown);
    
    // 点击外部关闭下拉菜单
    document.addEventListener('click', (e) => {
        if (!notificationBtn.contains(e.target) && !notificationDropdown.contains(e.target)) {
            notificationDropdown.classList.add('hidden');
        }
        if (!userMenu.contains(e.target) && !userMenuDropdown.contains(e.target)) {
            userMenuDropdown.classList.add('hidden');
        }
    });
    
    // 解析记录相关事件
    document.getElementById('exportRecordsBtn').addEventListener('click', exportRecords);
    
    // 筛选条件变化
    document.getElementById('dateFilter').addEventListener('change', applyFilters);
    document.getElementById('formatFilter').addEventListener('change', applyFilters);
    document.getElementById('statusFilter').addEventListener('change', applyFilters);
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    initEventListeners();
    loadParsedRecords();
});
