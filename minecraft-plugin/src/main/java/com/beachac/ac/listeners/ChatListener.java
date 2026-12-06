package com.beachac.ac.listeners;

import com.beachac.ac.BeachAC;
import com.beachac.ac.managers.PunishmentManager;
import io.papermc.paper.event.player.AsyncChatEvent;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;

public class ChatListener implements Listener {

    private final BeachAC plugin;

    public ChatListener(BeachAC plugin) {
        this.plugin = plugin;
    }

    @EventHandler(priority = EventPriority.HIGHEST, ignoreCancelled = true)
    public void onChat(AsyncChatEvent event) {
        Player player = event.getPlayer();
        PunishmentManager.MuteEntry mute = plugin.getPunishmentManager().getMute(player.getUniqueId());
        if (mute != null) {
            event.setCancelled(true);
            String msg = plugin.getConfig().getString("messages.muted",
                    "<red>You are muted and cannot chat.</red>");
            plugin.getServer().getScheduler().runTask(plugin, () -> {
                player.sendRichMessage(
                        plugin.getConfig().getString("messages.prefix", "") + msg
                );
            });
        }
    }
}
