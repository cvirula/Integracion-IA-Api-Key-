// Configuración de la API
const API_BASE_URL = 'http://localhost:3000';

// Elementos del DOM
const productForm = document.getElementById('productForm');
const productTableBody = document.getElementById('productTableBody');
const refreshBtn = document.getElementById('refreshBtn');
const loading = document.getElementById('loading');
const errorMessage = document.getElementById('errorMessage');
const emptyState = document.getElementById('emptyState');
const deleteModal = document.getElementById('deleteModal');
const closeModal = document.getElementById('closeModal');
const cancelDelete = document.getElementById('cancelDelete');
const confirmDelete = document.getElementById('confirmDelete');
const productToDelete = document.getElementById('productToDelete');
const notification = document.getElementById('notification');

// Variables globales
let productToDeleteId = null;

// Inicialización
document.addEventListener('DOMContentLoaded', () => {
    loadProducts();
    setupEventListeners();
});

// Configurar event listeners
function setupEventListeners() {
    // Formulario de productos
    productForm.addEventListener('submit', handleFormSubmit);
    
    // Botón de actualizar
    refreshBtn.addEventListener('click', loadProducts);
    
    // Modal de eliminación
    closeModal.addEventListener('click', hideDeleteModal);
    cancelDelete.addEventListener('click', hideDeleteModal);
    confirmDelete.addEventListener('click', handleDeleteConfirm);
    
    // Cerrar modal al hacer clic fuera
    deleteModal.addEventListener('click', (e) => {
        if (e.target === deleteModal) {
            hideDeleteModal();
        }
    });
    
    // Cerrar modal con Escape
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !deleteModal.classList.contains('hidden')) {
            hideDeleteModal();
        }
    });
}

// Manejar envío del formulario
async function handleFormSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(productForm);
    const product = {
        nombre: formData.get('nombre').trim(),
        precio: parseFloat(formData.get('precio'))
    };
    
    // Validación básica
    if (!product.nombre || !product.precio || product.precio < 0) {
        showNotification('Por favor, completa todos los campos correctamente', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/productos`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(product)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showNotification('Producto agregado exitosamente', 'success');
            productForm.reset();
            loadProducts();
        } else {
            throw new Error(result.error || 'Error al crear el producto');
        }
        
    } catch (error) {
        console.error('Error:', error);
        showNotification(`Error: ${error.message}`, 'error');
    }
}

// Cargar productos desde la API
async function loadProducts() {
    showLoading(true);
    hideError();
    
    try {
        const response = await fetch(`${API_BASE_URL}/productos`);
        const result = await response.json();
        
        if (response.ok) {
            displayProducts(result.productos);
        } else {
            throw new Error(result.error || 'Error al cargar los productos');
        }
        
    } catch (error) {
        console.error('Error:', error);
        showError(`Error al cargar productos: ${error.message}`);
    } finally {
        showLoading(false);
    }
}

// Mostrar productos en la tabla
function displayProducts(products) {
    if (products.length === 0) {
        showEmptyState();
        return;
    }
    
    hideEmptyState();
    
    productTableBody.innerHTML = products.map(product => {
        const precio = parseFloat(product.precio);
        return `
        <tr>
            <td>${product.id}</td>
            <td>${escapeHtml(product.nombre)}</td>
            <td>$${precio.toFixed(2)}</td>
            <td>${formatDate(product.created_at)}</td>
            <td>
                <div class="table-actions">
                    <button 
                        class="btn btn-danger btn-sm" 
                        onclick="showDeleteModal(${product.id}, '${escapeHtml(product.nombre)}', ${precio})"
                        title="Eliminar producto"
                    >
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </td>
        </tr>
        `;
    }).join('');
}

// Mostrar modal de confirmación para eliminar
function showDeleteModal(id, nombre, precio) {
    productToDeleteId = id;
    const precioNumero = parseFloat(precio);
    productToDelete.innerHTML = `
        <strong>ID:</strong> ${id}<br>
        <strong>Nombre:</strong> ${nombre}<br>
        <strong>Precio:</strong> $${precioNumero.toFixed(2)}
    `;
    deleteModal.classList.remove('hidden');
}

// Ocultar modal de eliminación
function hideDeleteModal() {
    deleteModal.classList.add('hidden');
    productToDeleteId = null;
}

// Confirmar eliminación
async function handleDeleteConfirm() {
    if (!productToDeleteId) return;
    
    try {
        const response = await fetch(`${API_BASE_URL}/productos/${productToDeleteId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showNotification('Producto eliminado exitosamente', 'success');
            hideDeleteModal();
            loadProducts();
        } else {
            throw new Error(result.error || 'Error al eliminar el producto');
        }
        
    } catch (error) {
        console.error('Error:', error);
        showNotification(`Error: ${error.message}`, 'error');
    }
}

// Funciones de utilidad para mostrar/ocultar elementos
function showLoading(show) {
    if (show) {
        loading.classList.remove('hidden');
        productTableBody.innerHTML = '';
    } else {
        loading.classList.add('hidden');
    }
}

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');
}

function hideError() {
    errorMessage.classList.add('hidden');
}

function showEmptyState() {
    emptyState.classList.remove('hidden');
    productTableBody.innerHTML = '';
}

function hideEmptyState() {
    emptyState.classList.add('hidden');
}

// Mostrar notificaciones
function showNotification(message, type = 'success') {
    const notificationContent = notification.querySelector('.notification-content');
    const notificationIcon = notification.querySelector('.notification-icon');
    const notificationMessage = notification.querySelector('.notification-message');
    
    // Configurar el tipo de notificación
    notification.className = `notification ${type}`;
    
    // Configurar el ícono según el tipo
    if (type === 'success') {
        notificationIcon.className = 'notification-icon fas fa-check-circle';
    } else if (type === 'error') {
        notificationIcon.className = 'notification-icon fas fa-exclamation-circle';
    }
    
    notificationMessage.textContent = message;
    
    // Mostrar la notificación
    notification.classList.remove('hidden');
    notification.classList.add('show');
    
    // Ocultar automáticamente después de 4 segundos
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            notification.classList.add('hidden');
        }, 300);
    }, 4000);
}

// Funciones de utilidad
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Verificar conexión con el servidor al cargar
async function checkServerConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        if (response.ok) {
            console.log('✅ Conexión con el servidor establecida');
        } else {
            throw new Error('Servidor no disponible');
        }
    } catch (error) {
        console.error('❌ Error de conexión:', error);
        showNotification('No se puede conectar con el servidor. Verifica que esté ejecutándose.', 'error');
    }
}

// Verificar conexión al cargar la página
checkServerConnection();
