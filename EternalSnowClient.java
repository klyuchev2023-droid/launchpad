package com.eternalsnow;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.MinecraftClient;

public class EternalSnowClient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        ClientPlayNetworking.registerGlobalReceiver(Payloads.OpenMenu.ID, (payload, context) -> {
            MinecraftClient mc = context.client();
            if (mc.currentScreen instanceof TeleportScreen screen) {
                screen.update(payload);
            } else {
                mc.setScreen(new TeleportScreen(payload));
            }
        });
    }
}
