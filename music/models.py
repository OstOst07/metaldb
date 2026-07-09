from django.db import models
from django.contrib.auth.models import User



class Genre(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Band(models.Model):
    name = models.CharField(max_length=200)
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)
    formed_year = models.IntegerField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    is_archived = models.BooleanField(default=False)

    def __str__(self):
        return self.name


class BandMember(models.Model):
    band = models.ForeignKey(Band, on_delete=models.CASCADE, related_name='members')
    name = models.CharField(max_length=200)
    instrument = models.CharField(max_length=100)
    joined_year = models.IntegerField(null=True, blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} - {self.instrument}"

class Person(models.Model):
    name = models.CharField(max_length=200)
    birth_year = models.IntegerField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    bio = models.TextField(blank=True)
    band = models.ForeignKey(Band, on_delete=models.CASCADE, null=True, blank=True)

    def __str__(self):
        return self.name


class BandPerson(models.Model):
    band = models.ForeignKey(Band, on_delete=models.CASCADE)
    person = models.ForeignKey(Person, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)
    joined_year = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.person.name} in {self.band.name} as {self.role}"


class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    band = models.ForeignKey(Band, on_delete=models.CASCADE)
    rating = models.IntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)
    is_hidden = models.BooleanField(default=False)


class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} - {self.created_at}"


