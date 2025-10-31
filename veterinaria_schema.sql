-- SCHEMA: Sistema de Monitoreo Veterinario

-- Tabla de Clientes (Dueños)
CREATE TABLE clientes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE,
    telefono VARCHAR(20),
    direccion TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de Mascotas
CREATE TABLE mascotas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    cliente_id UUID REFERENCES clientes(id) ON DELETE CASCADE,
    nombre VARCHAR(50) NOT NULL,
    especie VARCHAR(20) CHECK (especie IN ('Perro', 'Gato', 'Ave', 'Roedor', 'Reptil', 'Otro')),
    raza VARCHAR(50),
    fecha_nacimiento DATE,
    peso_kg DECIMAL(5,2),
    sexo CHAR(1) CHECK (sexo IN ('M', 'H')),
    color VARCHAR(30),
    esterilizado BOOLEAN DEFAULT FALSE,
    activo BOOLEAN DEFAULT TRUE,
    foto_url TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de Visitas Médicas
CREATE TABLE visitas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    mascota_id UUID REFERENCES mascotas(id) ON DELETE CASCADE,
    fecha_visita TIMESTAMP NOT NULL,
    motivo VARCHAR(100),
    diagnostico TEXT,
    tratamiento TEXT,
    peso_actual_kg DECIMAL(5,2),
    temperatura_c DECIMAL(3,1),
    costo_total DECIMAL(8,2),
    veterinario VARCHAR(100),
    notas TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de Vacunas
CREATE TABLE vacunas (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    mascota_id UUID REFERENCES mascotas(id) ON DELETE CASCADE,
    nombre_vacuna VARCHAR(100) NOT NULL,
    fecha_aplicacion DATE NOT NULL,
    fecha_proxima_dosis DATE,
    lote VARCHAR(50),
    veterinario VARCHAR(100),
    observaciones TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Tabla de Recordatorios/Alertas
CREATE TABLE recordatorios (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    mascota_id UUID REFERENCES mascotas(id) ON DELETE CASCADE,
    tipo VARCHAR(30) CHECK (tipo IN ('Vacuna', 'Desparasitación', 'Control', 'Medicación', 'Otro')),
    descripcion TEXT NOT NULL,
    fecha_programada DATE NOT NULL,
    completado BOOLEAN DEFAULT FALSE,
    fecha_completado TIMESTAMP,
    prioridad VARCHAR(10) CHECK (prioridad IN ('Baja', 'Media', 'Alta')),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Vista para dashboard principal
CREATE VIEW dashboard_mascotas AS
SELECT 
    m.id,
    m.nombre,
    m.especie,
    m.raza,
    m.fecha_nacimiento,
    EXTRACT(YEAR FROM AGE(m.fecha_nacimiento)) AS edad_años,
    m.peso_kg,
    c.nombre AS dueño,
    c.telefono,
    c.email,
    COUNT(DISTINCT v.id) AS total_visitas,
    MAX(v.fecha_visita) AS ultima_visita,
    COUNT(DISTINCT vac.id) AS total_vacunas,
    COUNT(DISTINCT CASE WHEN r.completado = FALSE AND r.fecha_programada >= CURRENT_DATE THEN r.id END) AS recordatorios_pendientes
FROM mascotas m
LEFT JOIN clientes c ON m.cliente_id = c.id
LEFT JOIN visitas v ON m.id = v.mascota_id
LEFT JOIN vacunas vac ON m.id = vac.mascota_id
LEFT JOIN recordatorios r ON m.id = r.mascota_id
WHERE m.activo = TRUE
GROUP BY m.id, m.nombre, m.especie, m.raza, m.fecha_nacimiento, m.peso_kg, c.nombre, c.telefono, c.email;

-- Índices para optimizar consultas
CREATE INDEX idx_mascotas_cliente ON mascotas(cliente_id);
CREATE INDEX idx_visitas_mascota ON visitas(mascota_id);
CREATE INDEX idx_visitas_fecha ON visitas(fecha_visita DESC);
CREATE INDEX idx_vacunas_mascota ON vacunas(mascota_id);
CREATE INDEX idx_recordatorios_fecha ON recordatorios(fecha_programada);
CREATE INDEX idx_recordatorios_pendientes ON recordatorios(completado, fecha_programada);

-- Datos de ejemplo (para demostración)
INSERT INTO clientes (nombre, email, telefono, direccion) VALUES
('María González', 'maria.g@email.com', '987654321', 'Av. Larco 123, Miraflores'),
('Carlos Rodríguez', 'carlos.r@email.com', '987654322', 'Jr. Arequipa 456, Lima'),
('Ana Torres', 'ana.t@email.com', '987654323', 'Calle Luna 789, San Isidro');

INSERT INTO mascotas (cliente_id, nombre, especie, raza, fecha_nacimiento, peso_kg, sexo, esterilizado) VALUES
((SELECT id FROM clientes WHERE email = 'maria.g@email.com'), 'Max', 'Perro', 'Labrador', '2020-03-15', 28.5, 'M', TRUE),
((SELECT id FROM clientes WHERE email = 'maria.g@email.com'), 'Luna', 'Gato', 'Siamés', '2021-07-20', 3.8, 'H', TRUE),
((SELECT id FROM clientes WHERE email = 'carlos.r@email.com'), 'Rocky', 'Perro', 'Bulldog Francés', '2019-11-05', 12.3, 'M', FALSE),
((SELECT id FROM clientes WHERE email = 'ana.t@email.com'), 'Michi', 'Gato', 'Persa', '2022-02-14', 4.2, 'H', TRUE);

-- Insertar visitas de ejemplo
INSERT INTO visitas (mascota_id, fecha_visita, motivo, diagnostico, peso_actual_kg, temperatura_c, costo_total, veterinario)
SELECT 
    id, 
    NOW() - INTERVAL '30 days', 
    'Control de rutina', 
    'Mascota en buen estado general', 
    peso_kg, 
    38.5, 
    150.00,
    'Dr. Pérez'
FROM mascotas
WHERE nombre = 'Max';

-- Insertar vacunas
INSERT INTO vacunas (mascota_id, nombre_vacuna, fecha_aplicacion, fecha_proxima_dosis, veterinario)
SELECT 
    id,
    'Séxtuple',
    CURRENT_DATE - INTERVAL '6 months',
    CURRENT_DATE + INTERVAL '6 months',
    'Dr. Pérez'
FROM mascotas
WHERE especie = 'Perro';

-- Insertar recordatorios
INSERT INTO recordatorios (mascota_id, tipo, descripcion, fecha_programada, prioridad)
SELECT 
    id,
    'Vacuna',
    'Refuerzo de vacuna antirrábica',
    CURRENT_DATE + INTERVAL '15 days',
    'Alta'
FROM mascotas
WHERE especie IN ('Perro', 'Gato');