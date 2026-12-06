package com.beachac.ac.managers;

import com.beachac.ac.BeachAC;
import org.bukkit.entity.Player;

import java.security.SecureRandom;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public class LinkManager {

    private final BeachAC plugin;
    private final Map<String, PendingLink> pending = new ConcurrentHashMap<>();
    private final SecureRandom random = new SecureRandom();
    private static final String CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"; // no ambiguous chars

    public LinkManager(BeachAC plugin) {
        this.plugin = plugin;
    }

    public static class PendingLink {
        public final UUID uuid;
        public final String name;
        public final long expiresAt;

        public PendingLink(UUID uuid, String name, long expiresAt) {
            this.uuid = uuid;
            this.name = name;
            this.expiresAt = expiresAt;
        }

        public boolean isExpired() {
            return System.currentTimeMillis() > expiresAt;
        }
    }

    public String createCode(Player player) {
        cleanup();
        // Reuse existing non-expired code for same player
        for (Map.Entry<String, PendingLink> e : pending.entrySet()) {
            if (e.getValue().uuid.equals(player.getUniqueId()) && !e.getValue().isExpired()) {
                return e.getKey();
            }
        }

        String code;
        do {
            code = generateCode(6);
        } while (pending.containsKey(code));

        long expiryMs = plugin.getConfig().getLong("link-code-expiry-seconds", 300L) * 1000L;
        pending.put(code, new PendingLink(
                player.getUniqueId(),
                player.getName(),
                System.currentTimeMillis() + expiryMs
        ));
        return code;
    }

    public PendingLink redeem(String code) {
        cleanup();
        PendingLink link = pending.remove(code.toUpperCase());
        if (link == null || link.isExpired()) {
            return null;
        }
        return link;
    }

    public PendingLink peek(String code) {
        cleanup();
        PendingLink link = pending.get(code.toUpperCase());
        if (link == null || link.isExpired()) {
            return null;
        }
        return link;
    }

    private String generateCode(int length) {
        StringBuilder sb = new StringBuilder(length);
        for (int i = 0; i < length; i++) {
            sb.append(CHARS.charAt(random.nextInt(CHARS.length())));
        }
        return sb.toString();
    }

    private void cleanup() {
        Iterator<Map.Entry<String, PendingLink>> it = pending.entrySet().iterator();
        while (it.hasNext()) {
            if (it.next().getValue().isExpired()) {
                it.remove();
            }
        }
    }
}
