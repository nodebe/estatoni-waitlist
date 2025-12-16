from django.contrib import admin
from .models import WaitlistEntry


@admin.register(WaitlistEntry)
class WaitlistEntryAdmin(admin.ModelAdmin):
    """Admin interface for managing waitlist entries"""

    list_display = ('first_name', 'email', 'referral_count', 'created_at', 'get_position_display')
    search_fields = ('first_name', 'email', 'referral_code')
    readonly_fields = ('id', 'referral_code', 'created_at', 'referral_count', 'get_position_display', 'get_referrals_list')
    list_per_page = 150

    fieldsets = (
        ('Personal Information', {
            'fields': ('first_name', 'email')
        }),
        ('Referral Information', {
            'fields': ('referral_code', 'referred_by', 'referral_count', 'get_referrals_list')
        }),
        ('Status', {
            'fields': ('get_position_display', 'created_at')
        }),
    )

    actions = ['export_as_csv']

    def get_position_display(self, obj):
        """Display user's position in waitlist"""
        return f"#{obj.get_position()}"

    get_position_display.short_description = "Position"

    def get_referrals_list(self, obj):
        """Display list of people referred by this user"""
        referrals = obj.referrals.all()
        if referrals:
            return ", ".join([f"{r.first_name} ({r.email})" for r in referrals])
        return "No referrals yet"

    get_referrals_list.short_description = "People Referred"

    def export_as_csv(self, request, queryset):
        """Export selected entries as CSV"""
        import csv
        from django.http import HttpResponse

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="waitlist_entries.csv"'

        writer = csv.writer(response)
        writer.writerow(
            ['Position', 'First Name', 'Email', 'Referral Code', 'Referral Count', 'Referred By', 'Created At'])

        for entry in queryset:
            writer.writerow([
                entry.get_position(),
                entry.first_name,
                entry.email,
                entry.referral_code,
                entry.referral_count,
                entry.referred_by.email if entry.referred_by else 'Direct',
                entry.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            ])

        return response

    export_as_csv.short_description = "Export selected as CSV"
