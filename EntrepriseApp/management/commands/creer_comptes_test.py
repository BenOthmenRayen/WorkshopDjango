"""Crée les 5 comptes de test du Workshop Sécurisation de l'API.

    uv run python manage.py creer_comptes_test

Le mot de passe est lu dans la variable TEST_PASSWORD du fichier .env :
il n'est jamais écrit dans le code ni poussé sur GitHub.
La commande peut être relancée sans risque (comptes et entreprises existants réutilisés).
"""
import os

from django.core.management.base import BaseCommand, CommandError

from EntrepriseApp.models import Entreprise, Utilisateur

# username, rôle, (raison sociale, type, matricule fiscal) ou None
COMPTES = [
    ('chargeur_a', 'chargeur', ('Entreprise chargeur A', 'chargeur', '9000001/A/A/M/000')),
    ('chargeur_b', 'chargeur', ('Entreprise chargeur B', 'chargeur', '9000002/A/A/M/000')),
    ('transporteur_a', 'transporteur', ('Entreprise transporteur A', 'transporteur', '9000003/A/A/M/000')),
    ('transporteur_b', 'transporteur', ('Entreprise transporteur B', 'transporteur', '9000004/A/A/M/000')),
    ('admin_a', 'admin', None),
]


def valeur_role(role):
    """Valeur réellement stockée dans le champ `roles` (l'admin est enregistré ' admin')."""
    for valeur, _libelle in Utilisateur._meta.get_field('roles').choices:
        if valeur.strip() == role:
            return valeur
    raise CommandError(f"Rôle inconnu : {role}")


class Command(BaseCommand):
    help = "Crée les comptes de test chargeur_a/b, transporteur_a/b et admin_a avec leurs entreprises."

    def handle(self, *args, **options):
        mot_de_passe = os.environ.get('TEST_PASSWORD')
        if not mot_de_passe:
            raise CommandError("Ajoutez TEST_PASSWORD=... dans le fichier .env (jamais sur GitHub).")

        for username, role, entreprise_info in COMPTES:
            user = Utilisateur.objects.filter(username=username).first()
            if user is None:
                user = Utilisateur(username=username, email=f'{username}@gmail.com')
            user.roles = valeur_role(role)
            user.is_staff = role == 'admin'  # accès à /admin/ pour admin_a
            user.set_password(mot_de_passe)
            user.save()  # save() génère user_id et appelle full_clean()

            if entreprise_info and getattr(user, 'entreprise', None) is None:
                raison_sociale, type_entreprise, matricule = entreprise_info
                entreprise = Entreprise(
                    raison_sociale=raison_sociale,
                    type_entreprise=type_entreprise,
                    matricule_fiscal=matricule,
                    adresse='Avenue Habib Bourguiba, 1000 Tunis',
                    gerant=user,
                )
                entreprise.full_clean()
                entreprise.save()

            entreprise = getattr(user, 'entreprise', None)
            self.stdout.write(self.style.SUCCESS(
                f"{username:15} role={role:13} entreprise={entreprise.pk if entreprise else '—'}"
            ))
        self.stdout.write("Comptes prêts. Mot de passe : valeur de TEST_PASSWORD dans .env")