# Asistente de Catta Nails 29

## Qué hace
- **Chat público** (botón «¿Te ayudo?» en todas las páginas): responde sobre servicios, técnicas, cursos, horarios y cancelación; reserva citas dentro del chat con las mismas funciones de la agenda; recoge interesadas en el curso; pasa a WhatsApp con el mensaje escrito.
- **Panel → Asistente**: conversaciones, «Lo que sabe» (textos que alimentan al bot), «Pídele cambios» (propone cambios de texto con antes/después; tú pulsas Aplicar; se puede deshacer) y «Gasto y topes».

## Sin clave de IA
Funciona por reglas y con datos reales (gratis). El asistente del panel solo entiende órdenes con comillas: `cambia la frase principal a «texto»`.

## Activar la IA (Gemini)
1. Crea la clave en aistudio.google.com/apikey (nunca la pegues en el chat).
2. Supabase → proyecto catta-nails → Edge Functions → Secrets: `GEMINI_API_KEY`. Opcionales: `GEMINI_MODEL`, `SITE_URL`.
3. En Google Cloud, pon un límite de gasto mensual.

## Costo (estimado)
Modelo Flash-Lite: unos US$0,25–0,54 entrada y US$1,25–4,50 salida por millón de tokens. Máximo ≈ US$1,7 por 1.000 mensajes con IA; las respuestas por reglas cuestan 0. Topes en «Gasto y topes»: por visitante/hora (20), por IP/hora (60), llamadas IA/día (300).

## Datos
Tablas nuevas: `chat_msgs`, `chat_usage` (RLS, sin acceso directo). RPC: `adm_chat_sessions`, `adm_chat_thread`, `adm_chat_usage`, `catta_chat_event`, `catta_usage_add`. Los mensajes se borran a los 90 días (cron `catta-chat-limpieza`); la IP se guarda cifrada (hash). SQL en `supabase/sql/03_asistente.sql`; función en `supabase/functions/catta-chat/`.

## Pendiente del dueño
Clave Gemini y límite de gasto; revisar «Lo que sabe»; precios reales si Pilar quiere que el bot los diga (hoy no da cifras).

## Qué necesitas para encender el asistente con IA
1. Clave de Gemini (gratis para empezar): aistudio.google.com/apikey → crear clave.
2. Supabase → proyecto catta-nails → Edge Functions → Secrets → añadir `GEMINI_API_KEY` (opcional `GEMINI_MODEL`, `SITE_URL`). Nunca pegues la clave en el chat.
3. En Google Cloud pon un límite de gasto para la clave.
4. Panel → Asistente → «Lo que sabe»: revisa precios y datos reales.
5. Publica la web nueva en Netlify para que aparezca la burbuja.
Sin clave el asistente ya responde con reglas (coste 0).

## Clientas: agregar, importar, exportar
Panel → Clientas: «+ Agregar clienta», «Importar lista» (.vcf/.csv de los contactos del móvil, o pegar «Nombre, teléfono») y «Exportar (Excel)». Lo importado queda sin promociones salvo que se marque el permiso (RGPD/LSSI). SQL: `supabase/sql/04_clientas_importar.sql`.
