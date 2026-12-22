package com.stardrift;

import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.model.BipedEntityModel;
import net.minecraft.client.render.entity.model.EntityModelLayers;
import net.minecraft.util.Identifier;

public class NebulaWardenRenderer extends MobEntityRenderer<NebulaWardenEntity, BipedEntityModel<NebulaWardenEntity>> {
    private static final Identifier TEXTURE = Identifier.of("stardrift", "textures/entity/nebula_warden.png");

    public NebulaWardenRenderer(EntityRendererFactory.Context ctx) {
        super(ctx, new BipedEntityModel<>(ctx.getPart(EntityModelLayers.ZOMBIE)), 0.6f);
    }

    @Override
    public Identifier getTexture(NebulaWardenEntity entity) {
        return TEXTURE;
    }
}
