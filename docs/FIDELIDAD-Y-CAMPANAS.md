# Listas, campañas, tarjeta de sellos y calamidad (panel → Clientas y Campañas)

## Listas de clientas (se calculan solas)
- **Recurrentes:** 2 visitas o más y siguen viniendo.
- **Nuevas:** una visita, o su primera cita ya reservada.
- **Por volver:** no tienen cita y su última visita fue hace más de 40 días.
- **Desertoras:** sin cita y más de 75 días sin venir.
- **Sin visitas:** reservaron pero nunca vinieron.
Los días se cambian en Campañas → «Listas: cuándo cambia cada clienta».

## Campañas
Campañas → «Nueva campaña»: eliges listas, oferta, fecha límite y mensaje (hay modelos: mes especial, día especial, te echo de menos, trae a una amiga). Se prepara un mensaje personalizado por clienta en WhatsApp → «Por enviar». Con «Enviar en cadena» se mandan uno tras otro con un toque cada uno. Cada campaña muestra cuántos se enviaron y cuántas reservaron después.
Todos los mensajes promocionales terminan con «Si prefieres no recibir promociones, respóndeme BAJA». Si alguien responde BAJA, en su ficha → Tarjeta → quitar «Acepta recibir promociones».

## Recuperar desertoras automáticamente
Campañas → activar. Cada día a las 10:00 (hora de España) se prepara el mensaje con la oferta para las desertoras (máx. 15 al día, una vez cada 90 días por clienta).

## Tarjeta de sellos
- Cada cita marcada como «Hecha» suma un sello y la clienta recibe su mensaje con el enlace a su tarjeta virtual (`/tarjeta`).
- Al llegar a la meta (5 por defecto) recibe el aviso del premio. Pilar lo canjea en la ficha → Tarjeta → «Canjear premio».
- Cada clienta tiene su enlace para amigas (`/r/CODIGO`). Si una amiga nueva reserva con ese enlace y **viene a su cita**, la clienta suma un sello (cuenta al asistir para evitar reservas falsas).
- Premio, meta y si las amigas cuentan se cambian en Campañas → «Tarjeta de sellos y amigas». Hay que escribir el premio real.

## Calamidad
Campañas → «Calamidad»: eliges rango y motivo → ves las citas afectadas → «Cancelar y avisar». Se cancelan, cada clienta recibe un aviso con disculpa y enlace para elegir otra hora, y esas horas quedan bloqueadas en la web.

## Recordatorios
Ya existían: cada cita prepara su recordatorio 24 h antes. En Inicio → «Mañana: confirma asistencia» → «Recordar a todas en cadena».

## Envío automático de verdad
Sin la API oficial de WhatsApp, cada mensaje se envía con un toque (WhatsApp no permite envíos masivos desde la app). Con la API (docs/WHATSAPP.md) salen solos: las promociones necesitan plantillas de **marketing** aprobadas por Meta y tienen coste por mensaje.
