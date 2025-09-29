const { query } = require('../config/database');
require('dotenv').config();

const createTable = async () => {
  try {
    // Crear tabla de productos si no existe
    await query(`
      CREATE TABLE IF NOT EXISTS productos (
        id SERIAL PRIMARY KEY,
        nombre VARCHAR(255) NOT NULL,
        precio DECIMAL(10,2) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
      )
    `);
    
    console.log('✅ Tabla productos creada exitosamente');
    
    // Insertar algunos datos de ejemplo
    const existingProducts = await query('SELECT COUNT(*) FROM productos');
    if (existingProducts.rows[0].count === '0') {
      await query(`
        INSERT INTO productos (nombre, precio) VALUES 
        ('Laptop Dell', 899.99),
        ('Mouse Logitech', 29.99),
        ('Teclado Mecánico', 79.99)
      `);
      console.log('✅ Datos de ejemplo insertados');
    }
    
  } catch (error) {
    console.error('❌ Error en migración:', error.message);
    process.exit(1);
  }
};

// Ejecutar migración si se llama directamente
if (require.main === module) {
  createTable()
    .then(() => {
      console.log('🎉 Migración completada');
      process.exit(0);
    })
    .catch((error) => {
      console.error('💥 Error en migración:', error);
      process.exit(1);
    });
}

module.exports = { createTable };
