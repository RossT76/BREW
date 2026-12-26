// BREW - Japantown Cafe: self service machines.
// Shows one button per BREW item, with its own picture. Other vending machines are not changed.

public func BrewVendingIcon(id: TweakDBID) -> CName {
  if id == t"Items.BREW_Coffee" { return n"coffee"; }
  if id == t"Items.BREW_Tea" { return n"tea"; }
  if id == t"Items.BREW_Water" { return n"water"; }
  if id == t"Items.BREW_Sandwich" { return n"sandwich"; }
  if id == t"Items.BREW_Pastry" { return n"pastry"; }
  if id == t"Items.BREW_NoodlePot" { return n"noodlepot"; }
  return n"";
}

// The shop holds one stack per unit, so keep the first stack of each BREW item.
@wrapMethod(VendingMachineControllerPS)
protected func GetShopStock() -> array<SItemStack> {
  let stock: array<SItemStack> = wrappedMethod();
  let result: array<SItemStack>;
  let seen: array<TweakDBID>;
  let id: TweakDBID;
  let i: Int32 = 0;
  while i < ArraySize(stock) {
    id = ItemID.GetTDBID(stock[i].itemID);
    if Equals(BrewVendingIcon(id), n"") || !ArrayContains(seen, id) {
      ArrayPush(seen, id);
      ArrayPush(result, stock[i]);
    }
    i += 1;
  }
  return result;
}

// Every buy action shares one widget name, so the screen only draws one button.
@addMethod(DispenceItemFromVendor)
public func SetBrewWidgetName(name: CName) -> Void {
  this.m_actionWidgetPackage.widgetName = NameToString(name);
}

@wrapMethod(VendingMachineControllerPS)
protected func ActionDispenceItemFromVendor(item: ItemID, price: Int32) -> ref<DispenceItemFromVendor> {
  let action: ref<DispenceItemFromVendor> = wrappedMethod(item, price);
  let icon: CName = BrewVendingIcon(ItemID.GetTDBID(item));
  if NotEquals(icon, n"") {
    action.SetBrewWidgetName(icon);
  }
  return action;
}

@wrapMethod(ImageActionButtonLogicController)
public func Initialize(gameController: ref<DeviceInkGameControllerBase>, widgetData: script_ref<SActionWidgetPackage>) -> Void {
  wrappedMethod(gameController, widgetData);
  let action: ref<DispenceItemFromVendor> = Deref(widgetData).action as DispenceItemFromVendor;
  if IsDefined(action) {
    let icon: CName = BrewVendingIcon(ItemID.GetTDBID(action.GetItemID()));
    if NotEquals(icon, n"") {
      inkImageRef.SetAtlasResource(this.m_tallImageWidget, r"brew\\items\\buttons.inkatlas");
      inkImageRef.SetTexturePart(this.m_tallImageWidget, icon);
      // Draw each picture at the size of the machine's button frame.
      let image: wref<inkWidget> = inkWidgetRef.Get(this.m_tallImageWidget);
      image.SetFitToContent(false);
      image.SetSize(Vector2(110.0, 140.0));
    }
  }
}
