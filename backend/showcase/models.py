from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

class Kategori(models.Model):
    nama = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)

    class Meta:
        verbose_name = 'Kategori'
        verbose_name_plural = 'Kategori'

    def __str__(self):
        return self.nama

class Karya(models.Model):
    class StatusModerasi(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        WAITING_APPROVAL = 'WAITING_APPROVAL', 'Menunggu Persetujuan'
        PUBLISHED = 'PUBLISHED', 'Dipublikasikan'
        REJECTED = 'REJECTED', 'Ditolak'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='karya_utama'
    )
    judul = models.CharField(max_length=255)
    deskripsi = models.TextField()
    kategori = models.ForeignKey(
        Kategori, 
        on_delete=models.PROTECT, 
        related_name='karya_list'
    )
    thumbnail = models.ImageField(upload_to='karya/thumbnails/')
    media_file = models.FileField(upload_to='karya/media/', blank=True, null=True)
    link_demo = models.URLField(blank=True, null=True)
    link_github = models.URLField(blank=True, null=True)
    dosen_pembimbing = models.CharField(max_length=200, blank=True)
    status_moderasi = models.CharField(
        max_length=20, 
        choices=StatusModerasi.choices, 
        default=StatusModerasi.DRAFT
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    anggota_tim = models.ManyToManyField(
        settings.AUTH_USER_MODEL, 
        blank=True, 
        related_name='karya_kolaborasi'
    )

    class Meta:
        verbose_name = 'Karya'
        verbose_name_plural = 'Karya'
        ordering = ['-created_at']

    def __str__(self):
        return self.judul

class Prestasi(models.Model):
    class TingkatPrestasi(models.TextChoices):
        LOKAL = 'LOKAL', 'Lokal'
        NASIONAL = 'NASIONAL', 'Nasional'
        INTERNASIONAL = 'INTERNASIONAL', 'Internasional'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='prestasi_list'
    )
    judul = models.CharField(max_length=255)
    deskripsi = models.TextField()
    tingkat = models.CharField(
        max_length=20, 
        choices=TingkatPrestasi.choices, 
        default=TingkatPrestasi.LOKAL
    )
    tahun = models.IntegerField()
    sertifikat = models.FileField(upload_to='prestasi/sertifikat/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Prestasi'
        verbose_name_plural = 'Prestasi'
        ordering = ['-tahun', '-created_at']

    def __str__(self):
        return f"{self.judul} ({self.get_tingkat_display()})"

class Komentar(models.Model):
    karya = models.ForeignKey(
        Karya, 
        on_delete=models.CASCADE, 
        related_name='komentar_list'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='komentar_user'
    )
    guest_name = models.CharField(max_length=100, blank=True, null=True)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Komentar'
        verbose_name_plural = 'Komentar'
        ordering = ['created_at']

    def __str__(self):
        if self.user:
            return f"Komentar {self.user.email} pada {self.karya.judul}"
        return f"Komentar {self.guest_name or 'Anonim'} pada {self.karya.judul}"

class Rating(models.Model):
    karya = models.ForeignKey(
        Karya, 
        on_delete=models.CASCADE, 
        related_name='rating_list'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='rating_user'
    )
    nilai = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Rating'
        verbose_name_plural = 'Rating'
        unique_together = ('karya', 'user') # Registered user can only rate once

    def __str__(self):
        return f"Rating {self.nilai} bintang untuk {self.karya.judul}"
