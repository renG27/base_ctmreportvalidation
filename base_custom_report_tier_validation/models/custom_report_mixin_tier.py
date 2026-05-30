from odoo import models, api

class CustomReportMixinTier(models.AbstractModel):
    _inherit = 'custom.report.mixin'

    def _get_tier_signature_data(self):
        """
        Mengekstrak riwayat tier validation (review_ids) menjadi list of dicts.
        Data ini akan dilooping otomatis oleh QWeb.
        """
        self.ensure_one()
        signatures = []
        
        # Mengecek apakah dokumen ini inherit tier.validation
        if hasattr(self, 'review_ids'):
            # Tarik tier review yang berstatus approved saja
            approved_reviews = self.review_ids.filtered(lambda r: r.status == 'approved').sorted(key=lambda r: r.id)
            
            for review in approved_reviews:
                # Mengambil tanda tangan. (Jika ada field custom 'sign_signature' di res.users, panggil. Jika tidak, kosongkan).
                sig_image = False
                if hasattr(review.done_by, 'sign_signature') and review.done_by.sign_signature:
                    sig_image = review.done_by.sign_signature
                
                # JIKA ANDA MENGGUNAKAN custom module (approval_line_ids), Anda tinggal ubah logic looping di method ini.
                
                signatures.append({
                    'title': 'Approved by:',
                    'name': review.done_by.name,
                    'date': review.reviewed_date,
                    'signature': sig_image,
                })
        
        return signatures

    def _is_report_draft(self):
        """
        Digunakan untuk trigger Watermark UNAPPROVED jika dokumen belum divalidasi.
        """
        # Standar field OCA base_tier_validation adalah 'validated'
        if hasattr(self, 'validated') and hasattr(self, 'review_ids'):
            if self.review_ids and not self.validated:
                return True # Butuh review, tapi belum selesai tervalidasi
        return False