package dev.aistudioproj.modtemplate.datagen;

import dev.aistudioproj.modtemplate.ModTemplate;
import net.minecraft.data.PackOutput;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraftforge.client.model.generators.ItemModelBuilder;
import net.minecraftforge.client.model.generators.ItemModelProvider;
import net.minecraftforge.common.data.ExistingFileHelper;
import net.minecraftforge.registries.RegistryObject;

/** Генерирует модели предметов (assets/<modid>/models/item). Модели BlockItem делает ModBlockStateProvider. */
public class ModItemModelProvider extends ItemModelProvider {
    public ModItemModelProvider(PackOutput output, ExistingFileHelper existingFileHelper) {
        super(output, ModTemplate.MODID, existingFileHelper);
    }

    @Override
    protected void registerModels() {
        // Пример (текстура: assets/<modid>/textures/item/<имя>.png):
        // simpleItem(ModItems.EXAMPLE_ITEM);
    }

    /** Плоский предмет с текстурой textures/item/<id>.png. */
    protected ItemModelBuilder simpleItem(RegistryObject<Item> item) {
        return withExistingParent(item.getId().getPath(), new ResourceLocation("item/generated"))
                .texture("layer0", new ResourceLocation(ModTemplate.MODID, "item/" + item.getId().getPath()));
    }
}
