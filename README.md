```markdown
# 🛡️ AI-Driven DevSecOps Privilege Audit Pipeline

![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)
![n8n](https://img.shields.io/badge/n8n-Workflow_Automation-orange?style=for-the-badge&logo=n8n)
![AI](https://img.shields.io/badge/AI-Gemini%20%2F%20LLM-purple?style=for-the-badge)
![Looker Studio](https://img.shields.io/badge/Looker_Studio-Dashboard-4285F4?style=for-the-badge&logo=google)

> 🏆 **Proyecto desarrollado para la CoderCup.**  
> Inspirado en el caso de uso *Monitoring access and privilege misuse* del artículo: [AI-Driven DevOps Infrastructure Automation 2026](https://geekssolutions.io/ai-driven-devops-infrastructure-automation-2026/).

## 🚀 Descripción del Proyecto

En entornos de infraestructura modernos, el mayor riesgo de seguridad suele provenir de permisos mal gestionados, configuraciones erróneas de `sudoers` o binarios SUID/SGID vulnerables. Auditar esto manualmente es inescalable.

Este proyecto es un **Pipeline DevSecOps automatizado de extremo a extremo** que escanea servidores Linux (Ubuntu 22.04+), envía la telemetría a través de n8n para ser analizada por un agente de Inteligencia Artificial (LLM), y documenta los hallazgos con recomendaciones en un dashboard interactivo en tiempo real.

## 🏗️ Arquitectura del Sistema

El flujo de trabajo consta de 4 pilares fundamentales:

1. **Extracción (Python):** El script `audit_privileges.py` se ejecuta localmente en el servidor objetivo. Recopila usuarios, analiza grupos sensibles (ej. `lxd`, `docker`, `sudo`), extrae reglas de `sudoers` y escanea directorios en busca de binarios SUID/SGID, filtrando el ruido del SO base.
2. **Orquestación (n8n):** Un webhook recibe el payload JSON, valida la estructura y gestiona el flujo de la información.
3. **Análisis con IA (LLM Agent):** Se utiliza un modelo de IA avanzado instruido con un System Prompt de ciberseguridad para evaluar los permisos bajo el Principio de Menor Privilegio (PoLP). La IA devuelve un JSON estructurado con la severidad y las recomendaciones.
4. **Visualización y Almacenamiento:** Los resultados se estructuran en Google Sheets, alimentando un dashboard interactivo en **Looker Studio**.

## ⚙️ Requisitos Previos

* Servidor objetivo con **Ubuntu 22.04 o superior**.
* **Python 3** (librerías estándar, no requiere dependencias externas como `pip install`).
* Instancia de **n8n** (Local o Cloud) con nodos de Advanced AI.
* Cuenta de **Google** (Sheets & Looker Studio).
* API Key de un proveedor de LLM (ej. Google Gemini).

## 🛠️ Instalación y Uso

### 1. Clonar el repositorio y preparar archivos
```bash
git clone https://github.com/RamonJVillarroel/devsecops-audit-pipeline.git
cd devsecops-audit-pipeline

```

Asegúrate de que en esta carpeta existan los siguientes tres archivos clave:

* `audit_privileges.py` (Script de extracción).
* `workflow-n8n.json` (El flujo orquestador exportado desde n8n).
* `README.md`

### 2. Configurar el Script de Auditoría

Edita el archivo `audit_privileges.py` y reemplaza la variable `webhook_url` con la URL de tu webhook de n8n:

```python
webhook_url = "[https://tu-n8n.com/webhook/auditoria-seguridad](https://tu-n8n.com/webhook/auditoria-seguridad)"

```

### 3. Importar el Flujo en n8n

1. Abre tu instancia de n8n y crea un nuevo flujo de trabajo.
2. Copia el contenido del archivo `workflow-n8n.json` incluido en este repositorio y pégalo directamente en el lienzo de n8n.
3. Conecta y configura tus propias credenciales de Google Sheets y la API Key de tu LLM dentro de los nodos correspondientes.

### 4. Ejecutar la Auditoría

Ejecuta el script en el servidor de destino con privilegios de superusuario para permitir la lectura de los directorios críticos:

```bash
sudo python3 audit_privileges.py

```

El script enviará los datos automáticamente a n8n, la IA procesará las vulnerabilidades y los resultados aparecerán estructurados en la hoja de calculo y dashboard.

## 📊 Dashboard de Visualización (Looker Studio)

Para facilitar la recreación del entorno visual, el panel interactivo ha sido convertido en una plantilla pública.

### Cómo clonar el Dashboard:
1. Asegúrate de haber ejecutado el flujo en n8n al menos una vez para que tu Google Sheet tenga los encabezados y datos iniciales.
2. Haz clic en el siguiente enlace para abrir la plantilla:
   👉 **[Plantilla del Dashboard DevSecOps en Looker Studio](https://datastudio.google.com/s/j_v8E-NaI54))**
3. Arriba a la derecha en Looker Studio, haz clic en los tres puntos verticales (`⋮`) y selecciona **Hacer una copia**.
4. En la ventana que aparece, el sistema te pedirá que selecciones una **Nueva fuente de datos**. Haz clic ahí, selecciona **Google Sheets**, y busca la hoja de cálculo donde n8n está guardando tus vulnerabilidades.
5. Haz clic en **Copiar informe**.

Con esto, tendrás una réplica exacta del panel, con los gráficos de anillo por severidad y la tabla con las recomendaciones, conectados directamente a tu propia infraestructura.

```

```