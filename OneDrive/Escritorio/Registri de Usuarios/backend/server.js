const fastify = require('fastify')({ logger: true });
const { testConnection, query } = require('./config/database');
const { createTable } = require('./migrations/migrate');

// Registrar CORS
fastify.register(require('@fastify/cors'), {
  origin: true,
  credentials: true
});

// Función para validar datos de producto
const validateProduct = (product) => {
  const errors = [];
  
  if (!product.nombre || typeof product.nombre !== 'string' || product.nombre.trim().length === 0) {
    errors.push('El nombre es requerido y debe ser una cadena no vacía');
  }
  
  if (!product.precio || isNaN(parseFloat(product.precio)) || parseFloat(product.precio) < 0) {
    errors.push('El precio es requerido y debe ser un número positivo');
  }
  
  return errors;
};

// Rutas de la API

// POST /productos - Crear un nuevo producto
fastify.post('/productos', async (request, reply) => {
  try {
    const { nombre, precio } = request.body;
    
    // Validar datos
    const errors = validateProduct({ nombre, precio });
    if (errors.length > 0) {
      return reply.status(400).send({
        error: 'Datos inválidos',
        details: errors
      });
    }
    
    // Insertar producto en la base de datos
    const result = await query(
      'INSERT INTO productos (nombre, precio) VALUES ($1, $2) RETURNING *',
      [nombre.trim(), parseFloat(precio)]
    );
    
    reply.status(201).send({
      message: 'Producto creado exitosamente',
      producto: result.rows[0]
    });
    
  } catch (error) {
    fastify.log.error(error);
    reply.status(500).send({
      error: 'Error interno del servidor',
      message: error.message
    });
  }
});

// GET /productos - Obtener todos los productos
fastify.get('/productos', async (request, reply) => {
  try {
    const result = await query('SELECT * FROM productos ORDER BY created_at DESC');
    
    reply.send({
      productos: result.rows,
      total: result.rows.length
    });
    
  } catch (error) {
    fastify.log.error(error);
    reply.status(500).send({
      error: 'Error interno del servidor',
      message: error.message
    });
  }
});

// DELETE /productos/:id - Eliminar un producto por ID
fastify.delete('/productos/:id', async (request, reply) => {
  try {
    const { id } = request.params;
    
    // Validar que el ID sea un número
    if (isNaN(parseInt(id))) {
      return reply.status(400).send({
        error: 'ID inválido',
        message: 'El ID debe ser un número'
      });
    }
    
    // Verificar si el producto existe
    const existingProduct = await query('SELECT * FROM productos WHERE id = $1', [id]);
    if (existingProduct.rows.length === 0) {
      return reply.status(404).send({
        error: 'Producto no encontrado',
        message: `No existe un producto con ID ${id}`
      });
    }
    
    // Eliminar el producto
    await query('DELETE FROM productos WHERE id = $1', [id]);
    
    reply.send({
      message: 'Producto eliminado exitosamente',
      producto: existingProduct.rows[0]
    });
    
  } catch (error) {
    fastify.log.error(error);
    reply.status(500).send({
      error: 'Error interno del servidor',
      message: error.message
    });
  }
});

// Ruta principal - Página de inicio de la API
fastify.get('/', async (request, reply) => {
  reply.send({
    message: 'API de Gestión de Productos',
    version: '1.0.0',
    endpoints: {
      productos: {
        'GET /productos': 'Obtener todos los productos',
        'POST /productos': 'Crear un nuevo producto',
        'DELETE /productos/:id': 'Eliminar un producto por ID'
      },
      salud: {
        'GET /health': 'Estado del servidor'
      }
    },
    frontend: 'http://localhost:8080',
    timestamp: new Date().toISOString()
  });
});

// Ruta de salud del servidor
fastify.get('/health', async (request, reply) => {
  reply.send({
    status: 'OK',
    timestamp: new Date().toISOString(),
    uptime: process.uptime()
  });
});

// Función para iniciar el servidor
const start = async () => {
  try {
    // Verificar conexión a la base de datos
    const dbConnected = await testConnection();
    if (!dbConnected) {
      throw new Error('No se pudo conectar a la base de datos');
    }
    
    // Ejecutar migraciones
    await createTable();
    
    // Iniciar servidor
    const port = process.env.PORT || 3000;
    const host = process.env.HOST || '0.0.0.0';
    
    await fastify.listen({ port, host });
    
    console.log(`🚀 Servidor ejecutándose en http://${host}:${port}`);
    console.log(`📋 Página de inicio: http://${host}:${port}/`);
    console.log(`📊 API productos: http://${host}:${port}/productos`);
    console.log(`❤️  Salud del servidor: http://${host}:${port}/health`);
    console.log(`🌐 Frontend: http://localhost:8080`);
    
  } catch (error) {
    fastify.log.error(error);
    process.exit(1);
  }
};

// Manejar cierre graceful del servidor
process.on('SIGINT', async () => {
  console.log('\n🛑 Cerrando servidor...');
  await fastify.close();
  process.exit(0);
});

// Iniciar servidor si se ejecuta directamente
if (require.main === module) {
  start();
}

module.exports = fastify;
