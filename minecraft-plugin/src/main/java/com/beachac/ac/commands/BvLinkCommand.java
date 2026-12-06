package com.beachac.ac.commands;

import com.beachac.ac.BeachAC;
import org.bukkit.command.Command;
import org.bukkit.command.CommandExecutor;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Player;
import org.jetbrains.annotations.NotNull;

public class BvLinkCommand implements CommandExecutor {

    private final BeachAC plugin;

    public BvLinkCommand(BeachAC plugin) {
        this.plugin = plugin;
    }

    @Override
    public boolean onCommand(@NotNull CommandSender sender, @NotNull Command command,
                             @NotNull String label, @NotNull String[] args) {
        if (!(sender instanceof Player player)) {
            sender.sendMessage("This command can only be used by players.");
            return true;
        }

        String code = plugin.getLinkManager().createCode(player);
        long minutes = plugin.getConfig().getLong("link-code-expiry-seconds", 300L) / 60;

        String msg = plugin.getConfig().getString("messages.link-code",
                        "<green>Your Discord link code is: <yellow><bold>%code%</bold></yellow>\n"
                                + "It expires in %minutes% minutes. Use <aqua>/link %code%</aqua> in Discord.</green>")
                .replace("%code%", code)
                .replace("%minutes%", String.valueOf(minutes));

        player.sendRichMessage(plugin.getConfig().getString("messages.prefix", "") + msg);
        return true;
    }
}
