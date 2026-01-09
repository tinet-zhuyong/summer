// JD管理页面功能实现

// 全局变量
let jds = [];
let currentPage = 1;
let recordsPerPage = 10;
let currentFilters = {};

// 初始化页面
function initJdManagement() {
    // 打开创建JD弹窗
    document.getElementById('createJdBtn').addEventListener('click', function() {
        document.getElementById('createJdModal').classList.remove('hidden');
        document.getElementById('manualInputSection').classList.remove('hidden');
        document.getElementById('screenshotSection').classList.add('hidden');
        resetForm();
    });
    
    // 关闭弹窗
    document.getElementById('closeModalBtn').addEventListener('click', function() {
        document.getElementById('createJdModal').classList.add('hidden');
    });
    
    document.getElementById('cancelBtn').addEventListener('click', function() {
        document.getElementById('createJdModal').classList.add('hidden');
    });
    
    // 创建方式切换
    document.getElementById('manualInputBtn').addEventListener('click', function() {
        document.getElementById('manualInputSection').classList.remove('hidden');
        document.getElementById('screenshotSection').classList.add('hidden');
    });
    
    document.getElementById('screenshotBtn').addEventListener('click', function() {
        document.getElementById('manualInputSection').classList.add('hidden');
        document.getElementById('screenshotSection').classList.remove('hidden');
    });
    
    // 截图上传
    document.getElementById('selectScreenshotBtn').addEventListener('click', function() {
        document.getElementById('screenshotInput').click();
    });
    
    document.getElementById('screenshotInput').addEventListener('change', handleScreenshotUpload);
    
    // 权重滑块事件
    const weightSliders = ['hardSkillsWeight', 'experienceWeight', 'educationWeight', 'projectWeight', 'intentionWeight'];
    weightSliders.forEach(sliderId => {
        const slider = document.getElementById(sliderId);
        const valueDisplay = document.getElementById(sliderId.replace('Weight', 'Value'));
        
        slider.addEventListener('input', function() {
            valueDisplay.textContent = this.value + '%';
        });
    });
    
    // 保存JD
    document.getElementById('saveJdBtn').addEventListener('click', saveJd);
    
    // 导入模板
    document.getElementById('importTemplateBtn').addEventListener('click', function() {
        document.getElementById('templateInput').click();
    });
    
    document.getElementById('templateInput').addEventListener('change', function(e) {
        const file = e.target.files[0];
        if (file) {
            // TODO: 实现模板导入功能
            showAlert('模板导入功能开发中', 'info');
        }
    });
    
    // 筛选事件
    document.getElementById('statusFilter').addEventListener('change', function() {
        currentFilters.status = this.value;
        currentPage = 1;
        loadJds();
    });
    
    document.getElementById('searchInput').addEventListener('input', function() {
        currentFilters.keyword = this.value;
        currentPage = 1;
        loadJds();
    });
    
    // 初始化加载JD列表
    loadJds();
}

// 重置表单
function resetForm() {
    document.getElementById('jobTitle').value = '';
    document.getElementById('department').value = '';
    document.getElementById('jobDescription').value = '';
    document.getElementById('keywords').value = '';
    document.getElementById('minExperience').value = '';
    document.getElementById('minEducation').value = '';
    document.getElementById('status').value = 'pending';
    
    // 重置权重
    document.getElementById('hardSkillsWeight').value = 40;
    document.getElementById('experienceWeight').value = 25;
    document.getElementById('educationWeight').value = 15;
    document.getElementById('projectWeight').value = 15;
    document.getElementById('intentionWeight').value = 5;
    
    // 更新显示值
    document.getElementById('hardSkillsValue').textContent = '40%';
    document.getElementById('experienceValue').textContent = '25%';
    document.getElementById('educationValue').textContent = '15%';
    document.getElementById('projectValue').textContent = '15%';
    document.getElementById('intentionValue').textContent = '5%';
    
    // 重置评分标准
    document.getElementById('gradeA').value = 85;
    document.getElementById('gradeB').value = 60;
}

// 处理截图上传
async function handleScreenshotUpload(e) {
    const file = e.target.files[0];
    if (file) {
        // 验证文件格式和大小
        if (!['image/jpeg', 'image/png', 'image/jpg'].includes(file.type)) {
            showAlert('请上传JPG或PNG格式的图片', 'warning');
            return;
        }
        
        if (file.size > 20 * 1024 * 1024) { // 20MB
            showAlert('图片大小不能超过20MB', 'warning');
            return;
        }
        
        // 显示识别进度
        const progressSection = document.getElementById('ocrProgress');
        const progressBar = document.getElementById('ocrProgressBar');
        progressSection.classList.remove('hidden');
        
        try {
            const formData = new FormData();
            formData.append('image', file);
            
            // 调用OCR API
            const response = await apiRequest('/jd/ocr', {
                method: 'POST',
                body: formData,
                headers: {
                    // 移除Content-Type，让浏览器自动设置
                }
            });
            
            // 更新进度条到100%
            progressBar.style.width = '100%';
            
            // 显示手动输入区域并填充识别结果
            setTimeout(() => {
                progressSection.classList.add('hidden');
                document.getElementById('manualInputSection').classList.remove('hidden');
                document.getElementById('screenshotSection').classList.add('hidden');
                
                // 填充识别结果
                if (response.job_title) document.getElementById('jobTitle').value = response.job_title;
                if (response.department) document.getElementById('department').value = response.department;
                if (response.description) document.getElementById('jobDescription').value = response.description;
                if (response.skills) document.getElementById('keywords').value = response.skills.join(', ');
                if (response.min_experience) document.getElementById('minExperience').value = response.min_experience;
                if (response.min_education) document.getElementById('minEducation').value = response.min_education;
                
                showAlert('截图识别完成，已填充到表单', 'success');
            }, 500);
        } catch (error) {
            progressSection.classList.add('hidden');
            showAlert('截图识别失败：' + error.message, 'error');
        }
    }
}

// 加载JD列表
async function loadJds(page = 1) {
    currentPage = page;
    
    try {
        const urlParams = new URLSearchParams({
            page: page,
            per_page: recordsPerPage,
            ...currentFilters
        });
        
        const response = await apiRequest(`/jd?${urlParams.toString()}`);
        jds = response.jds;
        const totalPages = response.total_pages;
        
        updateJdTable();
        updatePagination(totalPages);
    } catch (error) {
        console.error('加载JD列表失败:', error);
        showAlert('加载职位列表失败', 'error');
    }
}

// 更新JD表格
function updateJdTable() {
    const tableBody = document.querySelector('#jdTable tbody');
    if (!tableBody) return;
    
    // 清空表格
    tableBody.innerHTML = '';
    
    if (jds.length === 0) {
        tableBody.innerHTML = `
            <tr>
                <td colspan="6" class="px-6 py-4 text-center text-gray-500">暂无职位数据</td>
            </tr>
        `;
        return;
    }
    
    // 填充数据
    jds.forEach(jd => {
        const statusClass = {
            'pending': 'bg-yellow-100 text-yellow-800',
            'active': 'bg-green-100 text-green-800',
            'closed': 'bg-red-100 text-red-800'
        }[jd.status] || 'bg-gray-100 text-gray-800';
        
        const statusText = {
            'pending': '待审核',
            'active': '已发布',
            'closed': '已关闭'
        }[jd.status] || '未知';
        
        const row = document.createElement('tr');
        row.innerHTML = `
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">${jd.job_title}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">${jd.department}</td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">${formatDate(jd.created_at)}</td>
            <td class="px-6 py-4 whitespace-nowrap">
                <span class="px-2 inline-flex text-xs leading-5 font-semibold rounded-full ${statusClass}">${statusText}</span>
            </td>
            <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-500">${jd.matching_rule || '默认规则'}</td>
            <td class="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                <a href="#" class="text-blue-600 hover:text-blue-500 mr-3" onclick="viewJd(${jd.id})">查看详情</a>
                <a href="#" class="text-yellow-600 hover:text-yellow-500 mr-3" onclick="editJd(${jd.id})">编辑</a>
                ${jd.status === 'active' ? 
                    `<a href="#" class="text-red-600 hover:text-red-500" onclick="changeJdStatus(${jd.id}, 'closed')">关闭</a>` : 
                    `<a href="#" class="text-green-600 hover:text-green-500" onclick="changeJdStatus(${jd.id}, 'active')">发布</a>`
                }
            </td>
        `;
        
        tableBody.appendChild(row);
    });
}

// 更新分页
function updatePagination(totalPages) {
    const paginationContainer = document.querySelector('.pagination');
    if (!paginationContainer) return;
    
    let paginationHTML = '';
    
    // 上一页按钮
    paginationHTML += `
        <a href="#" class="relative inline-flex items-center px-2 py-2 rounded-l-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50" onclick="loadJds(${Math.max(1, currentPage - 1)})">
            <span class="sr-only">上一页</span>
            <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
            </svg>
        </a>
    `;
    
    // 页码按钮
    const startPage = Math.max(1, currentPage - 2);
    const endPage = Math.min(totalPages, startPage + 4);
    
    if (startPage > 1) {
        paginationHTML += `
            <a href="#" class="relative inline-flex items-center px-4 py-2 border border-gray-300 bg-white text-sm font-medium text-gray-700 hover:bg-gray-50" onclick="loadJds(1)">1</a>
        `;
        if (startPage > 2) {
            paginationHTML += `
                <span class="relative inline-flex items-center px-4 py-2 border border-gray-300 bg-white text-sm font-medium text-gray-700">...</span>
            `;
        }
    }
    
    for (let i = startPage; i <= endPage; i++) {
        const activeClass = i === currentPage ? 'bg-blue-50 text-blue-600' : 'bg-white text-gray-700 hover:bg-gray-50';
        paginationHTML += `
            <a href="#" class="relative inline-flex items-center px-4 py-2 border border-gray-300 ${activeClass} text-sm font-medium" onclick="loadJds(${i})"><strong>${i}</strong></a>
        `;
    }
    
    if (endPage < totalPages) {
        if (endPage < totalPages - 1) {
            paginationHTML += `
                <span class="relative inline-flex items-center px-4 py-2 border border-gray-300 bg-white text-sm font-medium text-gray-700">...</span>
            `;
        }
        paginationHTML += `
            <a href="#" class="relative inline-flex items-center px-4 py-2 border border-gray-300 bg-white text-sm font-medium text-gray-700 hover:bg-gray-50" onclick="loadJds(${totalPages})"><strong>${totalPages}</strong></a>
        `;
    }
    
    // 下一页按钮
    paginationHTML += `
        <a href="#" class="relative inline-flex items-center px-2 py-2 rounded-r-md border border-gray-300 bg-white text-sm font-medium text-gray-500 hover:bg-gray-50" onclick="loadJds(${Math.min(totalPages, currentPage + 1)})">
            <span class="sr-only">下一页</span>
            <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
            </svg>
        </a>
    `;
    
    paginationContainer.innerHTML = paginationHTML;
}

// 保存JD
async function saveJd() {
    // 表单验证
    const jobTitle = document.getElementById('jobTitle').value;
    const department = document.getElementById('department').value;
    const jobDescription = document.getElementById('jobDescription').value;
    
    if (!jobTitle || !department || !jobDescription) {
        showAlert('请填写必填字段', 'warning');
        return;
    }
    
    // 收集表单数据
    const formData = {
        job_title: jobTitle,
        department: department,
        description: jobDescription,
        skills: document.getElementById('keywords').value.split(',').map(skill => skill.trim()).filter(skill => skill),
        min_experience: parseInt(document.getElementById('minExperience').value) || 0,
        min_education: document.getElementById('minEducation').value,
        status: document.getElementById('status').value,
        matching_rules: {
            hard_skills_weight: parseInt(document.getElementById('hardSkillsWeight').value),
            experience_weight: parseInt(document.getElementById('experienceWeight').value),
            education_weight: parseInt(document.getElementById('educationWeight').value),
            project_weight: parseInt(document.getElementById('projectWeight').value),
            intention_weight: parseInt(document.getElementById('intentionWeight').value)
        },
        grading_criteria: {
            grade_a: parseInt(document.getElementById('gradeA').value),
            grade_b: parseInt(document.getElementById('gradeB').value)
        }
    };
    
    try {
        // 调用API保存JD
        await apiRequest('/jd', {
            method: 'POST',
            body: JSON.stringify(formData)
        });
        
        // 关闭弹窗并刷新列表
        document.getElementById('createJdModal').classList.add('hidden');
        showAlert('职位创建成功', 'success');
        loadJds(1);
    } catch (error) {
        console.error('保存JD失败:', error);
        showAlert('职位创建失败：' + error.message, 'error');
    }
}

// 查看JD详情
function viewJd(jdId) {
    // TODO: 实现查看详情功能
    showAlert('查看详情功能开发中', 'info');
}

// 编辑JD
function editJd(jdId) {
    // TODO: 实现编辑功能
    showAlert('编辑功能开发中', 'info');
}

// 更改JD状态
async function changeJdStatus(jdId, newStatus) {
    try {
        await apiRequest(`/jd/${jdId}/status`, {
            method: 'PUT',
            body: JSON.stringify({ status: newStatus })
        });
        
        const statusText = newStatus === 'active' ? '发布' : '关闭';
        showAlert(`职位${statusText}成功`, 'success');
        loadJds(currentPage);
    } catch (error) {
        console.error('更改JD状态失败:', error);
        showAlert('状态更新失败', 'error');
    }
}

// 辅助函数
function resetForm() {
    document.getElementById('jobTitle').value = '';
    document.getElementById('department').value = '';
    document.getElementById('jobDescription').value = '';
    document.getElementById('keywords').value = '';
    document.getElementById('minExperience').value = '';
    document.getElementById('minEducation').value = '';
    document.getElementById('status').value = 'pending';
    
    // 重置权重滑块
    document.getElementById('hardSkillsWeight').value = 40;
    document.getElementById('experienceWeight').value = 25;
    document.getElementById('educationWeight').value = 15;
    document.getElementById('projectWeight').value = 15;
    document.getElementById('intentionWeight').value = 5;
    
    // 更新权重显示
    document.getElementById('hardSkillsValue').textContent = '40%';
    document.getElementById('experienceValue').textContent = '25%';
    document.getElementById('educationValue').textContent = '15%';
    document.getElementById('projectValue').textContent = '15%';
    document.getElementById('intentionValue').textContent = '5%';
    
    // 重置评分标准
    document.getElementById('gradeA').value = 85;
    document.getElementById('gradeB').value = 60;
}

// 格式化日期
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('zh-CN');
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', initJdManagement);
