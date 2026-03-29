import discord
from discord import app_commands
from discord.ext import commands

TOKEN = "MTQ4NzcwOTE2NjUyMzkxMjIwMg.G9ehIe.qAvnT9EfhDxOY4gj3ygqAor0RXm4ZPsXjxK3Z0"

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

# 유저별 데이터 저장 (간단 버전: 메모리)
user_data = {}

# ✅ 버튼 UI
class ClanView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=None)
        self.user_id = user_id

    @discord.ui.button(label="🏆 승리", style=discord.ButtonStyle.green)
    async def win(self, interaction: discord.Interaction, button: discord.ui.Button):
        data = user_data.setdefault(self.user_id, {"wins": 0, "losses": 0})
        data["wins"] += 1

        await update_embed(interaction, self.user_id)

    @discord.ui.button(label="💀 패배", style=discord.ButtonStyle.red)
    async def lose(self, interaction: discord.Interaction, button: discord.ui.Button):
        data = user_data.setdefault(self.user_id, {"wins": 0, "losses": 0})
        data["losses"] += 1

        await update_embed(interaction, self.user_id)


# ✅ 임베드 업데이트 함수
async def update_embed(interaction, user_id):
    data = user_data[user_id]
    wins = data["wins"]
    losses = data["losses"]
    total = wins + losses   

    rate = 0 if total == 0 else round((wins / total) * 100, 2)

    embed = discord.Embed(
        title="🎮 클랜전 기록",
        color=0x5865F2
    )

    embed.add_field(name="🏆 승리", value=f"{wins}판", inline=True)
    embed.add_field(name="💀 패배", value=f"{losses}판", inline=True)
    embed.add_field(name="📈 승률", value=f"{rate}%", inline=False)

    # ✅ 서버 로고
    if interaction.guild.icon:
        embed.set_thumbnail(url=interaction.guild.icon.url)

    embed.set_footer(text=f"{interaction.user.name}님의 기록")

    await interaction.response.edit_message(embed=embed, view=ClanView(user_id))


# ✅ 슬래시 명령어
@tree.command(name="클랜전", description="클랜전 기록을 시작합니다")
async def clan(interaction: discord.Interaction):
    user_id = interaction.user.id

    # 초기 데이터
    user_data.setdefault(user_id, {"wins": 0, "losses": 0})

    data = user_data[user_id]

    embed = discord.Embed(
        title="🎮 클랜전 기록 시작",
        description="아래 버튼을 눌러 결과를 기록하세요",
        color=0x5865F2
    )

    embed.add_field(name="🏆 승리", value=f"{data['wins']}판", inline=True)
    embed.add_field(name="💀 패배", value=f"{data['losses']}판", inline=True)
    embed.add_field(name="📈 승률", value="0%", inline=False)

    # ✅ 서버 로고 표시
    if interaction.guild.icon:
        embed.set_thumbnail(url=interaction.guild.icon.url)

    view = ClanView(user_id)

    await interaction.response.send_message(embed=embed, view=view)


@bot.event
async def on_ready():
    await tree.sync()
    print(f"{bot.user} 실행됨!")

bot.run(TOKEN)