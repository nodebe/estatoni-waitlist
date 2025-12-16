from django.db import models
from django.utils import timezone
import uuid


class WaitlistEntry(models.Model):
    """Model to store waitlist email submissions"""
    first_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    referral_code = models.CharField(max_length=8, unique=True, blank=True)
    referred_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referrals'
    )
    referral_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = "Waitlist Entry"
        verbose_name_plural = "Waitlist Entries"
        ordering = ['created_at']

    def __str__(self):
        return f"{self.first_name} - {self.email}"

    def save(self, *args, **kwargs):
        if not self.referral_code:
            self.referral_code = self.generate_referral_code()
        super().save(*args, **kwargs)

    def generate_referral_code(self):
        """Generate a unique 8-character referral code"""
        import random
        import string
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            if not WaitlistEntry.objects.filter(referral_code=code).exists():
                return code

    def get_position(self):
        """Get the user's position in the waitlist"""
        return WaitlistEntry.objects.filter(created_at__lt=self.created_at).count() + 1

    def get_referral_url(self, request):
        """Generate the referral URL"""
        from django.urls import reverse
        path = reverse('waitlist:index')
        return request.build_absolute_uri(f"{path}?ref={self.referral_code}")