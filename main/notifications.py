from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags


def send_booking_status_email(booking, old_status=None):
    """Отправка email об изменении статуса бронирования"""
    subject = f'Статус бронирования #{booking.id} изменён'
    context = {
        'booking': booking,
        'old_status': old_status,
        'site_url': settings.SITE_URL,
    }
    html_message = render_to_string('main/emails/booking_status.html', context)
    plain_message = strip_tags(html_message)

    send_mail(
        subject,
        plain_message,
        settings.DEFAULT_FROM_EMAIL,
        [booking.user.email],
        html_message=html_message,
        fail_silently=False,
    )