from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

from core.scheduler import set_task_to_run
from .forms import WaitlistForm
from .models import WaitlistEntry


def send_welcome_email(entry, request):
    """Send welcome email with referral link"""
    position = entry.get_position()
    referral_url = entry.get_referral_url(request)

    # Email subject
    subject = f"You're #{position} on the Estatoni Waitlist! 🎉"

    # Context for email template
    context = {
        'first_name': entry.first_name,
        'position': position,
        'referral_url': referral_url,
    }

    # Render HTML email from template
    html_message = render_to_string('emails/waitlist-success-email.html', context)

    # Plain text version
    plain_message = strip_tags(html_message)

    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[entry.email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def lead_view(request):
    return render(request, "waitlist/lead.html")


@require_http_methods(["GET", "POST"])
def waitlist_view(request):
    """Handle both landing page display and form submission"""

    # Check for referral code in URL
    referral_code = request.GET.get('ref')
    referrer = None

    if referral_code:
        try:
            referrer = WaitlistEntry.objects.get(referral_code=referral_code)
            # Store in session for later use
            request.session['referral_code'] = referral_code
        except WaitlistEntry.DoesNotExist:
            pass

    if request.method == 'POST':
        form = WaitlistForm(request.POST)

        if form.is_valid():
            entry = form.save(commit=False)

            # Handle referral
            referral_code = request.session.get('referral_code')
            if referral_code:
                try:
                    referrer = WaitlistEntry.objects.get(referral_code=referral_code)
                    entry.referred_by = referrer
                    # Increment referrer's count
                    referrer.referral_count += 1
                    referrer.save()
                    # Clear session
                    del request.session['referral_code']
                except WaitlistEntry.DoesNotExist:
                    pass

            entry.save()

            # Send welcome email
            _ = set_task_to_run(task=send_welcome_email, entry=entry, request=request)

            # Store entry ID in session for success page
            request.session['new_entry_id'] = str(entry.id)

            # Redirect to same page with success parameter
            messages.success(request, "Email added successfully!")
            return redirect('waitlist:success')
        else:
            # Add error messages for toast notifications
            for field, errors in form.errors.items():
                for error in errors:
                    if field == '__all__':
                        messages.error(request, error)
                    else:
                        messages.error(request, f"{error}")

            # Render with form errors
            return render(request, 'waitlist/index.html', {
                'form': form,
                'success': False
            })

    # GET request - display the landing page
    form = WaitlistForm()
    return render(request, 'waitlist/index.html', {'form': form})


def waitlist_success(request):
    """Success page after form submission"""
    entry_id = request.session.get('new_entry_id')

    context = {
        'form': WaitlistForm(),
        'success': True
    }

    if entry_id:
        try:
            entry = WaitlistEntry.objects.get(id=entry_id)
            context['entry'] = entry
            context['position'] = entry.get_position()
            context['referral_url'] = entry.get_referral_url(request)
            # Clear from session
            del request.session['new_entry_id']
        except WaitlistEntry.DoesNotExist:
            pass

    return render(request, 'waitlist/index.html', context)
