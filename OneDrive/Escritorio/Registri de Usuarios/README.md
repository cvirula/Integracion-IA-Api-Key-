# 🛍️ Sistema de Gestión de Productos

Una aplicación web completa para gestionar productos con backend en Fastify y frontend en HTML/CSS/JavaScript, utilizando PostgreSQL como base de datos.

## 🚀 Características

- **Backend**: API REST con Fastify
- **Base de datos**: PostgreSQL con migraciones automáticas
- **Frontend**: Interfaz moderna y responsiva
- **Docker**: Contenedores para fácil despliegue
- **Funcionalidades**:
  - ✅ Agregar nuevos productos
  - 📋 Visualizar lista de productos
  - 🗑️ Eliminar productos
  - 🔄 Actualización en tiempo real

## 📋 Requisitos

- Docker y Docker Compose
- Node.js 18+ (para desarrollo local)
- Git

## 🛠️ Instalación y Configuración

### Opción 1: Con Docker (Recomendado)

1. **Clonar el repositorio**
   ```bash
   git clone <tu-repositorio>
   cd productos-app
   ```

2. **Configurar variables de entorno**
   ```bash
   cp env.example .env
   ```
   Edita el archivo `.env` si necesitas cambiar la configuración.

3. **Ejecutar con Docker Compose**
   ```bash
   docker-compose up -d
   ```

4. **Verificar que los servicios estén funcionando**
   ```bash
   docker-compose ps
   ```

### Opción 2: Desarrollo Local

1. **Configurar PostgreSQL**
   - Instalar PostgreSQL
   - Crear base de datos: `productos_db`
   - Usuario: `postgres`, Contraseña: `password`

2. **Configurar Backend**
   ```bash
   cd backend
   npm install
   cp env.example .env
   npm run migrate
   npm start
   ```

3. **Configurar Frontend**
   - Usar Live Server o cualquier servidor web
   - Abrir `frontend/index.html`

## 🌐 Acceso a la Aplicación

- **Frontend**: http://localhost:8080
- **Backend API**: http://localhost:3000
- **Base de datos**: localhost:5432

## 📚 API Endpoints

### Productos

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/productos` | Obtener todos los productos |
| `POST` | `/productos` | Crear un nuevo producto |
| `DELETE` | `/productos/:id` | Eliminar un producto por ID |

### Ejemplos de uso

**Crear producto:**
```bash
curl -X POST http://localhost:3000/productos \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Laptop Dell", "precio": 899.99}'
```

**Obtener productos:**
```bash
curl http://localhost:3000/productos
```

**Eliminar producto:**
```bash
curl -X DELETE http://localhost:3000/productos/1
```

## 🗂️ Estructura del Proyecto

```
productos-app/
├── backend/
│   ├── config/
│   │   └── database.js          # Configuración de PostgreSQL
│   ├── migrations/
│   │   └── migrate.js           # Migraciones de base de datos
│   ├── package.json             # Dependencias del backend
│   ├── server.js                # Servidor principal Fastify
│   ├── Dockerfile               # Imagen Docker del backend
│   └── env.example              # Variables de entorno ejemplo
├── frontend/
│   ├── index.html               # Página principal
│   ├── styles.css               # Estilos CSS
│   └── script.js                # Lógica JavaScript
├── docker-compose.yml           # Configuración de contenedores
├── env.example                  # Variables de entorno globales
└── README.md                    # Este archivo
```

## 🔧 Comandos Útiles

### Docker
```bash
# Iniciar servicios
docker-compose up -d

# Ver logs
docker-compose logs -f

# Detener servicios
docker-compose down

# Reconstruir contenedores
docker-compose up --build

# Acceder al contenedor de la base de datos
docker-compose exec postgres psql -U postgres -d productos_db
```

### Desarrollo
```bash
# Instalar dependencias
cd backend && npm install

# Ejecutar migraciones
npm run migrate

# Modo desarrollo (con nodemon)
npm run dev

# Ejecutar en producción
npm start
```

## 🐛 Solución de Problemas

### Error de conexión a la base de datos
- Verificar que PostgreSQL esté ejecutándose
- Comprobar las variables de entorno en `.env`
- Revisar los logs: `docker-compose logs postgres`

### Error de CORS en el frontend
- Verificar que el backend esté ejecutándose en el puerto 3000
- Comprobar la configuración de CORS en `server.js`

### Puerto ya en uso
- Cambiar los puertos en `docker-compose.yml`
- O detener otros servicios que usen los mismos puertos

## 📊 Base de Datos

### Estructura de la tabla `productos`

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | SERIAL PRIMARY KEY | Identificador único |
| `nombre` | VARCHAR(255) | Nombre del producto |
| `precio` | DECIMAL(10,2) | Precio del producto |
| `created_at` | TIMESTAMP | Fecha de creación |
| `updated_at` | TIMESTAMP | Fecha de actualización |

## 🎨 Características del Frontend

- **Diseño responsivo**: Funciona en móviles y escritorio
- **Interfaz moderna**: Gradientes y animaciones CSS
- **Validación**: Validación de formularios en tiempo real
- **Notificaciones**: Sistema de notificaciones toast
- **Confirmaciones**: Modal de confirmación para eliminaciones
- **Estados de carga**: Indicadores visuales durante las operaciones

## 🔒 Seguridad

- Validación de datos en backend y frontend
- Sanitización de entradas HTML
- Usuario no-root en contenedores Docker
- Variables de entorno para configuración sensible

## 📈 Próximas Mejoras

- [ ] Autenticación de usuarios
- [ ] Edición de productos
- [ ] Búsqueda y filtros
- [ ] Paginación
- [ ] Categorías de productos
- [ ] Imágenes de productos
- [ ] Reportes y estadísticas

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 👨‍💻 Autor

Desarrollado como proyecto de demostración de una aplicación web completa con Fastify y PostgreSQL.

---

**¡Gracias por usar esta aplicación! 🎉**
