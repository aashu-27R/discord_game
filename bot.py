"""
Discord Tic-Tac-Toe Bot
=========================
Wraps game_engine.py in a Discord bot using discord.py's slash commands
and Button-based UI (discord.ui.View). Game state is kept per-message via
a View instance, so multiple games can run concurrently in different
channels without shared/global state.

Commands:
  /tictactoe @opponent   -- start a human-vs-human game
  /tictactoe             -- start a game against the unbeatable AI

NOTE ON SCOPE: this file has not been run against a live Discord gateway
in the environment that built it (no outbound network access to discord.com
here). The game logic it wraps (game_engine.py) is fully unit tested and
verified. Before treating this as "deployed," run it with a real bot token
in a Discord developer application and confirm the commands register and
the buttons respond as expected.
"""

import discord
from discord import app_commands
from discord.ext import commands

from game_engine import Board, PLAYER_X, PLAYER_O, best_move, other, EMPTY

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree


class TicTacToeButton(discord.ui.Button):
    def __init__(self, index: int):
        # 3x3 grid: row = index // 3, so we manually set row for layout
        super().__init__(style=discord.ButtonStyle.secondary, label="\u200b", row=index // 3)
        self.index = index

    async def callback(self, interaction: discord.Interaction):
        view: "TicTacToeView" = self.view
        await view.handle_move(interaction, self.index)


class TicTacToeView(discord.ui.View):
    def __init__(self, player_x: discord.abc.User, player_o, is_ai_game: bool):
        super().__init__(timeout=300)
        self.board = Board()
        self.player_x = player_x
        self.player_o = player_o  # discord.abc.User or None if AI
        self.is_ai_game = is_ai_game
        self.current = PLAYER_X
        self.buttons: list[TicTacToeButton] = []

        for i in range(9):
            btn = TicTacToeButton(i)
            self.buttons.append(btn)
            self.add_item(btn)

    def current_user_id(self):
        return self.player_x.id if self.current == PLAYER_X else (
            self.player_o.id if self.player_o else None
        )

    def render_status(self) -> str:
        winner = self.board.winner()
        if winner:
            winner_user = self.player_x if winner == PLAYER_X else self.player_o
            name = winner_user.mention if winner_user else "AI"
            return f"{name} ({winner}) wins!"
        if self.board.is_full():
            return "It's a draw!"
        turn_user = self.player_x if self.current == PLAYER_X else self.player_o
        turn_name = turn_user.mention if turn_user else "AI"
        return f"{turn_name}'s turn ({self.current})"

    async def handle_move(self, interaction: discord.Interaction, index: int):
        # Enforce turn order for human-vs-human games
        if not self.is_ai_game and interaction.user.id != self.current_user_id():
            await interaction.response.send_message("It's not your turn.", ephemeral=True)
            return

        if self.board.cells[index] != EMPTY:
            await interaction.response.send_message("That cell is taken.", ephemeral=True)
            return

        self.board.place(index, self.current)
        self._sync_buttons()

        if self.board.is_terminal():
            self._disable_all()
            await interaction.response.edit_message(content=self.render_status(), view=self)
            return

        self.current = other(self.current)

        # AI's turn
        if self.is_ai_game and self.current == PLAYER_O:
            ai_move = best_move(self.board, PLAYER_O)
            self.board.place(ai_move, PLAYER_O)
            self._sync_buttons()
            if self.board.is_terminal():
                self._disable_all()
                await interaction.response.edit_message(content=self.render_status(), view=self)
                return
            self.current = PLAYER_X

        await interaction.response.edit_message(content=self.render_status(), view=self)

    def _sync_buttons(self):
        for i, btn in enumerate(self.buttons):
            cell = self.board.cells[i]
            if cell != EMPTY:
                btn.label = cell
                btn.disabled = True
                btn.style = (
                    discord.ButtonStyle.danger if cell == PLAYER_X else discord.ButtonStyle.success
                )

    def _disable_all(self):
        for btn in self.buttons:
            btn.disabled = True


@tree.command(name="tictactoe", description="Start a Tic-Tac-Toe game (vs a friend or the AI)")
@app_commands.describe(opponent="Mention a user to challenge them, or leave blank to play the AI")
async def tictactoe(interaction: discord.Interaction, opponent: discord.User = None):
    is_ai_game = opponent is None
    view = TicTacToeView(player_x=interaction.user, player_o=opponent, is_ai_game=is_ai_game)
    await interaction.response.send_message(content=view.render_status(), view=view)


if __name__ == "__main__":
    import os

    token = os.environ.get("DISCORD_BOT_TOKEN")
    if not token:
        raise SystemExit(
            "Set DISCORD_BOT_TOKEN before running. This file is not runnable "
            "without a real bot token registered in the Discord Developer Portal."
        )
    bot.run(token)
