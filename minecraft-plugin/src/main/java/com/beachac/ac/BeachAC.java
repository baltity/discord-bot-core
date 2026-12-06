package com.beachac.ac;

import com.beachac.ac.api.ApiServer;
import com.beachac.ac.commands.BvLinkCommand;
import com.beachac.ac.listeners.ChatListener;
import com.beachac.ac.managers.LinkManager;
import com.beachac.ac.managers.PunishmentManager;
import org.bukkit.plugin.java.JavaPlugin;

public final class BeachAC extends JavaPlugin {

    private static BeachAC instance;
    private ApiServer apiServer;
    private LinkManager linkManager;
    private PunishmentManager punishmentManager;

    @Override
    public void onEnable() {
        instance = this;
        saveDefaultConfig();

        this.linkManager = new LinkManager(this);
        this.punishmentManager = new PunishmentManager(this);
        this.punishmentManager.load();

        // Register command
        var bvlink = getCommand("bvlink");
        if (bvlink != null) {
            bvlink.setExecutor(new BvLinkCommand(this));
        }

        // Register listeners
        getServer().getPluginManager().registerEvents(new ChatListener(this), this);

        // Start HTTP API
        String host = getConfig().getString("api.host", "127.0.0.1");
        int port = getConfig().getInt("api.port", 8765);
        String token = getConfig().getString("api.token", "change-me");

        try {
            this.apiServer = new ApiServer(this, host, port, token);
            this.apiServer.start();
            getLogger().info("HTTP API listening on " + host + ":" + port);
        } catch (Exception e) {
            getLogger().severe("Failed to start HTTP API: " + e.getMessage());
            e.printStackTrace();
            getServer().getPluginManager().disablePlugin(this);
            return;
        }

        // Expiration task
        long interval = getConfig().getLong("expiration-check-interval-ticks", 1200L);
        getServer().getScheduler().runTaskTimer(this, () -> {
            punishmentManager.expirePunishments();
        }, interval, interval);

        getLogger().info("BeachAC enabled.");
    }

    @Override
    public void onDisable() {
        if (apiServer != null) {
            apiServer.stop();
        }
        if (punishmentManager != null) {
            punishmentManager.save();
        }
        getLogger().info("BeachAC disabled.");
    }

    public static BeachAC getInstance() {
        return instance;
    }

    public LinkManager getLinkManager() {
        return linkManager;
    }

    public PunishmentManager getPunishmentManager() {
        return punishmentManager;
    }
}
