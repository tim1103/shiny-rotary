// 电教设备报修管理系统 - 主 JavaScript

// DOM 加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    // 自动隐藏消息提示（5 秒后）
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });

    // 表单验证
    const forms = document.querySelectorAll('form[data-validate]');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('error');
                } else {
                    field.classList.remove('error');
                }
            });
            
            if (!isValid) {
                e.preventDefault();
                alert('请填写所有必填字段');
            }
        });
    });

    // 图片预览
    const photoInput = document.getElementById('photos');
    if (photoInput) {
        photoInput.addEventListener('change', function(e) {
            const preview = document.getElementById('photo-preview');
            if (preview) {
                preview.innerHTML = '';
                const files = e.target.files;
                
                for (let i = 0; i < files.length; i++) {
                    const file = files[i];
                    const reader = new FileReader();
                    
                    reader.onload = function(e) {
                        const img = document.createElement('img');
                        img.src = e.target.result;
                        img.className = 'preview-image';
                        preview.appendChild(img);
                    };
                    
                    reader.readAsDataURL(file);
                }
            }
        });
    }

    // 状态筛选
    const statusFilter = document.getElementById('status-filter');
    if (statusFilter) {
        statusFilter.addEventListener('change', function() {
            const url = new URL(window.location);
            if (this.value) {
                url.searchParams.set('status', this.value);
            } else {
                url.searchParams.delete('status');
            }
            window.location.href = url.toString();
        });
    }

    // 搜索功能
    const searchForm = document.getElementById('search-form');
    if (searchForm) {
        const searchInput = searchForm.querySelector('[name="search"]');
        if (searchInput) {
            searchInput.addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    searchForm.submit();
                }
            });
        }
    }

    // 确认对话框
    const confirmButtons = document.querySelectorAll('[data-confirm]');
    confirmButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            const message = this.getAttribute('data-confirm');
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });

    // 打印功能
    const printButtons = document.querySelectorAll('[data-print]');
    printButtons.forEach(button => {
        button.addEventListener('click', function() {
            window.print();
        });
    });

    // 星级评价
    const ratingStars = document.querySelectorAll('.rating-stars');
    ratingStars.forEach(container => {
        const stars = container.querySelectorAll('.star');
        const ratingInput = container.querySelector('input[type="hidden"]');
        
        stars.forEach(star => {
            star.addEventListener('click', function() {
                const rating = this.getAttribute('data-rating');
                ratingInput.value = rating;
                
                stars.forEach((s, index) => {
                    if (index < rating) {
                        s.classList.add('active');
                    } else {
                        s.classList.remove('active');
                    }
                });
            });
            
            star.addEventListener('mouseenter', function() {
                const rating = this.getAttribute('data-rating');
                stars.forEach((s, index) => {
                    if (index < rating) {
                        s.classList.add('hover');
                    }
                });
            });
            
            star.addEventListener('mouseleave', function() {
                stars.forEach(s => s.classList.remove('hover'));
            });
        });
    });

    // 表格行点击
    const clickableRows = document.querySelectorAll('tr[data-clickable]');
    clickableRows.forEach(row => {
        row.addEventListener('click', function(e) {
            // 如果点击的是按钮或链接，不触发
            if (e.target.tagName === 'BUTTON' || e.target.tagName === 'A' || e.target.closest('.btn')) {
                return;
            }
            const url = this.getAttribute('data-clickable');
            if (url) {
                window.location.href = url;
            }
        });
    });

    // 倒计时刷新（用于状态更新页面）
    const autoRefresh = document.querySelector('[data-auto-refresh]');
    if (autoRefresh) {
        const interval = parseInt(autoRefresh.getAttribute('data-auto-refresh')) || 30000;
        setInterval(() => {
            location.reload();
        }, interval);
    }
});

// 工具函数
function formatDate(dateString) {
    if (!dateString) return '-';
    const date = new Date(dateString);
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function getStatusText(status) {
    const statusMap = {
        'pending': '待处理',
        'processing': '维修中',
        'completed': '已完成',
        'unfixable': '无法修复'
    };
    return statusMap[status] || status;
}

function getPriorityText(priority) {
    const priorityMap = {
        'low': '低',
        'normal': '普通',
        'high': '高',
        'urgent': '紧急'
    };
    return priorityMap[priority] || priority;
}

// AJAX 请求封装
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('API request failed:', error);
        throw error;
    }
}

// 导出函数（用于管理员导出）
function exportToCSV(filename, data) {
    if (!data || data.length === 0) {
        alert('没有数据可导出');
        return;
    }
    
    const headers = Object.keys(data[0]);
    const csv = [
        headers.join(','),
        ...data.map(row => 
            headers.map(header => 
                `"${row[header] || ''}"`
            ).join(',')
        )
    ].join('\n');
    
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    link.click();
}
