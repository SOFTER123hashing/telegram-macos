#include "boxes/contacts_box.h"
#include "calls/calls_box_controller.h"
#include <QtWidgets/QAbstractButton>
#include <QtWidgets/QHBoxLayout>
#include <QtGui/QPainter>

namespace Dialogs {
namespace {

class MacTabButton final : public QAbstractButton {
public:
	MacTabButton(QWidget *parent, const style::icon &glyph, bool current)
	: QAbstractButton(parent), _glyph(glyph), _current(current) {
		setCursor(Qt::PointingHandCursor);
		setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Expanding);
	}

private:
	void paintEvent(QPaintEvent *) override {
		QPainter p(this);
		p.setRenderHint(QPainter::Antialiasing);
		const auto active = _current || isDown() || hasFocus();
		if (active || underMouse()) {
			auto fill = st::windowBgActive->c;
			fill.setAlpha(isDown() ? 60 : (active ? 35 : 18));
			p.setPen(Qt::NoPen);
			p.setBrush(fill);
			p.drawRoundedRect(rect(), height() / 2., height() / 2.);
		}
		_glyph.paint(p, QPoint((width() - _glyph.width()) / 2,
			(height() - _glyph.height()) / 2), width(),
			active ? st::windowActiveTextFg->c : st::windowFg->c);
	}
	const style::icon &_glyph;
	const bool _current;
};

class MacTabBar final : public QWidget {
public:
	explicit MacTabBar(QWidget *parent) : QWidget(parent) {
		const auto row = new QHBoxLayout(this);
		row->setSpacing(0);
		const auto gap = st::macTabInset;
		row->setContentsMargins(gap, gap, gap, gap);
	}

	void addTab(const style::icon &glyph, const QString &title,
			bool current, Fn<void()> action) {
		const auto button = new MacTabButton(this, glyph, current);
		button->setToolTip(title);
		button->setAccessibleName(title);
		connect(button, &QAbstractButton::clicked, this,
			[action = std::move(action)] { action(); });
		layout()->addWidget(button);
	}

private:
	void paintEvent(QPaintEvent *) override {
		QPainter p(this);
		p.setRenderHint(QPainter::Antialiasing);
		p.setPen(st::windowBgRipple->c);
		p.setBrush(st::windowBgOver->c);
		p.drawRoundedRect(QRectF(rect()).adjusted(.5,.5,-.5,-.5),
			height() / 2., height() / 2.);
	}
};
