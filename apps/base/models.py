from django.db import models


class Department(models.Model):
    name = models.CharField("Nomi", max_length=255)

    class Meta:
        verbose_name = "kafedra"
        verbose_name_plural = "Kafedralar"

    def __str__(self):
        return self.name


class ContactUs(models.Model):
    name = models.CharField("Ism", max_length=255)
    email = models.EmailField("Email manzil", blank=True, null=True)
    phone = models.CharField("Telefon raqam", max_length=255)
    description = models.TextField("Xabar matni")

    class Meta:
        verbose_name = "xabar"
        verbose_name_plural = "Aloqa xabarlari"

    def __str__(self):
        return f"{self.name} {self.email}"
