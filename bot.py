import discord
from discord import app_commands

TOKEN = "MTUwMjE5MTE1NDYzNDk0ODY4Mg.G7mbHq.NLaQvSO9UeBQj4EMjHwNcf5hVGmY1xSSzuowC0"
GUILD_ID = 1386815442890395679

intents = discord.Intents.default()
guild = discord.Object(id=GUILD_ID)

stock = {
    "labo": {},
    "maison": {},
    "arme": {}
}

historique = {
    "labo": [],
    "maison": [],
    "arme": []
}


class Bot(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        self.add_view(CoffreView("labo"))
        self.add_view(CoffreView("maison"))
        self.add_view(CoffreView("arme"))
        await self.tree.sync(guild=guild)


bot = Bot()


class CoffreModal(discord.ui.Modal):
    def __init__(self, coffre, action):
        super().__init__(title=f"{action} coffre {coffre}")

        self.coffre = coffre
        self.action = action

        self.objet = discord.ui.TextInput(
            label="Objet",
            placeholder="Exemple : Arme, Chargeur, Munition"
        )

        self.quantite = discord.ui.TextInput(
            label="Quantité",
            placeholder="Exemple : 5"
        )

        self.add_item(self.objet)
        self.add_item(self.quantite)

    async def on_submit(self, interaction: discord.Interaction):
        if not self.quantite.value.isdigit():
            await interaction.response.send_message("❌ Quantité invalide.", ephemeral=True)
            return

        objet = self.objet.value.lower()
        quantite = int(self.quantite.value)

        stock[self.coffre].setdefault(objet, 0)

        if self.action == "Dépôt":
            stock[self.coffre][objet] += quantite
        else:
            stock[self.coffre][objet] -= quantite
            if stock[self.coffre][objet] < 0:
                stock[self.coffre][objet] = 0

        historique[self.coffre].append(
            f"{self.action} | {self.objet.value} x{quantite} | {interaction.user.name}"
        )

        await interaction.response.send_message("✅ Action enregistrée.", ephemeral=True)

        await interaction.channel.send(
            f"📦 **Coffre {self.coffre}**\n"
            f"Action : **{self.action}**\n"
            f"Objet : **{self.objet.value}**\n"
            f"Quantité : **{quantite}**\n"
            f"Stock restant : **{stock[self.coffre][objet]}**\n"
            f"Par : {interaction.user.mention}"
        )


class CoffreView(discord.ui.View):
    def __init__(self, coffre):
        super().__init__(timeout=None)
        self.add_item(BoutonDepot(coffre))
        self.add_item(BoutonRetrait(coffre))
        self.add_item(BoutonReset(coffre))


class BoutonDepot(discord.ui.Button):
    def __init__(self, coffre):
        super().__init__(
            label="Déposer",
            emoji="➕",
            style=discord.ButtonStyle.success,
            custom_id=f"{coffre}_depot"
        )
        self.coffre = coffre

    async def callback(self, interaction):
        await interaction.response.send_modal(CoffreModal(self.coffre, "Dépôt"))


class BoutonRetrait(discord.ui.Button):
    def __init__(self, coffre):
        super().__init__(
            label="Retirer",
            emoji="➖",
            style=discord.ButtonStyle.danger,
            custom_id=f"{coffre}_retrait"
        )
        self.coffre = coffre

    async def callback(self, interaction):
        await interaction.response.send_modal(CoffreModal(self.coffre, "Retrait"))


class BoutonReset(discord.ui.Button):
    def __init__(self, coffre):
        super().__init__(
            label="Reset complet",
            emoji="🗑️",
            style=discord.ButtonStyle.secondary,
            custom_id=f"{coffre}_reset"
        )
        self.coffre = coffre

    async def callback(self, interaction):
        stock[self.coffre].clear()
        historique[self.coffre].clear()
        await interaction.response.send_message(
            f"🗑️ Coffre {self.coffre} reset.",
            ephemeral=True
        )


async def afficher_stock(interaction, coffre):
    if not stock[coffre]:
        await interaction.response.send_message(f"📦 Coffre {coffre} vide.")
        return

    texte = f"📦 **Stock coffre {coffre}**\n\n"
    for objet, quantite in stock[coffre].items():
        texte += f"• {objet} : {quantite}\n"

    await interaction.response.send_message(texte)


async def afficher_historique(interaction, coffre):
    if not historique[coffre]:
        await interaction.response.send_message(f"📜 Aucun historique {coffre}.")
        return

    texte = f"📜 **Historique coffre {coffre}**\n\n"
    for ligne in historique[coffre][-15:]:
        texte += f"• {ligne}\n"

    await interaction.response.send_message(texte)


@bot.tree.command(name="coffre_labo", description="Afficher le coffre labo", guild=guild)
async def coffre_labo(interaction):
    await interaction.response.send_message("🧪 **Coffre labo**", view=CoffreView("labo"))


@bot.tree.command(name="stock_labo", description="Voir stock labo", guild=guild)
async def stock_labo(interaction):
    await afficher_stock(interaction, "labo")


@bot.tree.command(name="historique_labo", description="Voir historique labo", guild=guild)
async def historique_labo(interaction):
    await afficher_historique(interaction, "labo")


@bot.tree.command(name="coffre_maison", description="Afficher le coffre maison", guild=guild)
async def coffre_maison(interaction):
    await interaction.response.send_message("🏠 **Coffre maison**", view=CoffreView("maison"))


@bot.tree.command(name="stock_maison", description="Voir stock maison", guild=guild)
async def stock_maison(interaction):
    await afficher_stock(interaction, "maison")


@bot.tree.command(name="historique_maison", description="Voir historique maison", guild=guild)
async def historique_maison(interaction):
    await afficher_historique(interaction, "maison")


@bot.tree.command(name="coffre_arme", description="Afficher le coffre arme", guild=guild)
async def coffre_arme(interaction):
    await interaction.response.send_message("🔫 **Coffre arme**", view=CoffreView("arme"))


@bot.tree.command(name="stock_arme", description="Voir stock arme", guild=guild)
async def stock_arme(interaction):
    await afficher_stock(interaction, "arme")


@bot.tree.command(name="historique_arme", description="Voir historique arme", guild=guild)
async def historique_arme(interaction):
    await afficher_historique(interaction, "arme")


@bot.event
async def on_ready():
    print(f"✅ Connecté : {bot.user}")


bot.run(TOKEN)